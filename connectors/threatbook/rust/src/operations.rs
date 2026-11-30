// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    CheckIPReputationInput, CheckIPReputationOutput, Client, generated_definitions,
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use std::net::IpAddr;

use std::{sync::Arc, time::SystemTime};

/// Reads one inbound IP reputation verdict with the current API key.
pub struct CheckIPReputationOperation(pub(crate) Arc<Client>);
impl Query for CheckIPReputationOperation {
    type Input = CheckIPReputationInput;
    type Output = CheckIPReputationOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::CheckIPReputation::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.check_address(call, input) {
            Ok(verdict) => QueryAttempt::branch("found", verdict, Receipt::default(), None),
            Err(ThreatBookFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "threatbook",
                    "checkIPReputation",
                    "ThreatBook IP reputation lookup requires another attempt",
                ),
                delay,
            ),
            Err(ThreatBookFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                CheckIPReputationOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "threatbook",
                    "checkIPReputation",
                    "ThreatBook IP reputation lookup could not be completed",
                )),
            ),
        }
    }
}
/// Bind checkIPReputation to its typed Step input and branches.
pub fn new_check_ip_reputation_step<I>(
    config: QueryStepConfig<I, CheckIPReputationOperation>,
) -> Result<QueryStep<I, CheckIPReputationOperation>, ValidationError> {
    if config.connection.provider != "threatbook" {
        return Err(ValidationError::new(
            "ThreatBook connection provider differs",
        ));
    }
    QueryStep::new(config)
}
enum ThreatBookFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl ThreatBookFailure {
    fn protocol() -> Self {
        Self::Branch("invalidResponse", FailureKind::Protocol)
    }
    fn unavailable() -> Self {
        Self::Retry(FailureKind::Availability, 0.0)
    }
    fn invalid_credentials() -> Self {
        Self::Branch("defect", FailureKind::Authentication)
    }
}
impl Client {
    fn check_address(
        &self,
        call: &Call<'_>,
        input: &CheckIPReputationInput,
    ) -> Result<CheckIPReputationOutput, ThreatBookFailure> {
        let address = input
            .ip_address
            .parse::<IpAddr>()
            .map_err(|_| ThreatBookFailure::Branch("defect", FailureKind::Validation))?
            .to_canonical();
        let credentials = self
            .credentials
            .resolve(call)
            .map_err(|_| ThreatBookFailure::invalid_credentials())?;
        let key = credentials.api_key.reveal();
        if key.is_empty() || key.len() > 1024 || !key.bytes().all(|b| (33..=126).contains(&b)) {
            return Err(ThreatBookFailure::invalid_credentials());
        }
        let query = providerhttp::encode_query_values(&std::collections::BTreeMap::from([
            ("apikey".into(), vec![key.to_owned()]),
            ("lang".into(), vec!["en".into()]),
            ("resource".into(), vec![address.to_string()]),
        ]));
        let request = ProviderHttpRequest::new(
            "GET",
            format!("https://api.threatbook.cn/v3/scene/ip_reputation?{query}"),
        )
        .header("Accept", "application/json");
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| ThreatBookFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            429 => return Err(ThreatBookFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(ThreatBookFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    ThreatBookFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => ThreatBookFailure::unavailable(),
            })?;
        let status = response.status();
        let fallback = || match status {
            200 => ThreatBookFailure::protocol(),
            401 => ThreatBookFailure::Branch("providerRejected", FailureKind::Authentication),
            403 => ThreatBookFailure::Branch("providerRejected", FailureKind::Authorization),
            _ => ThreatBookFailure::Branch("providerRejected", FailureKind::ProviderRejection),
        };
        let wire: ProviderFields =
            serde_json::from_str(&String::from_utf8_lossy(&bytes)).map_err(|_| fallback())?;
        let code: i64 = wire
            .optional("response_code")
            .flatten()
            .ok_or_else(fallback)?;
        let message: String = wire
            .optional("verbose_msg")
            .ok_or_else(fallback)?
            .unwrap_or_default();
        let data: std::collections::BTreeMap<String, Option<ProviderFields>> = wire
            .optional("data")
            .ok_or_else(fallback)?
            .unwrap_or_default();
        let mut entries = Vec::new();
        for (ip, fields) in data {
            let fields = fields.unwrap_or_default();
            let verdict: Option<bool> = fields.optional("is_malicious").ok_or_else(fallback)?;
            let confidence_level: String = fields
                .optional("confidence_level")
                .ok_or_else(fallback)?
                .unwrap_or_default();
            let severity: String = fields
                .optional("severity")
                .ok_or_else(fallback)?
                .unwrap_or_default();
            let judgments: Vec<Option<String>> = fields
                .optional("judgments")
                .ok_or_else(fallback)?
                .unwrap_or_default();
            entries.push((ip, verdict, confidence_level, severity, judgments));
        }
        match code {
            0 => {}
            2 => return Err(ThreatBookFailure::Branch("noData", FailureKind::NotFound)),
            -4 if message == "Frequent Limitation" => {
                return Err(ThreatBookFailure::Retry(FailureKind::RateLimit, delay));
            }
            -5 | -11 => return Err(ThreatBookFailure::Retry(FailureKind::Availability, delay)),
            _ => {
                return Err(ThreatBookFailure::Branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                ));
            }
        }
        if status != 200 || entries.len() != 1 {
            return Err(ThreatBookFailure::protocol());
        }
        let (ip, verdict, confidence_level, severity, labels) =
            entries.pop().ok_or_else(ThreatBookFailure::protocol)?;
        if ip.parse::<IpAddr>().map(|ip| ip.to_canonical()) != Ok(address)
            || confidence_level.len() > 16
            || severity.len() > 16
            || labels.len() > 20
        {
            return Err(ThreatBookFailure::protocol());
        }
        let judgments = labels
            .into_iter()
            .map(|s| {
                s.filter(|s| !s.is_empty() && s.len() <= 80)
                    .ok_or_else(ThreatBookFailure::protocol)
            })
            .collect::<Result<Vec<_>, _>>()?;
        Ok(CheckIPReputationOutput {
            is_malicious: verdict.ok_or_else(ThreatBookFailure::protocol)?,
            confidence_level,
            severity,
            judgments,
        })
    }
}
