// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, ContractSummary, ListContractsInput, ListContractsOutput, generated_definitions,
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use md5::{Digest, Md5};

use std::{sync::Arc, time::SystemTime};

/// Reads one bounded Qiyuesuo directory page with fresh signing credentials.
pub struct ListContractsOperation(pub(crate) Arc<Client>);
impl Query for ListContractsOperation {
    type Input = ListContractsInput;
    type Output = ListContractsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContracts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.list_page(call, input) {
            Ok(page) => QueryAttempt::branch("listed", page, Receipt::default(), None),
            Err(QiyuesuoFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "qiyuesuo",
                    "listContracts",
                    "Qiyuesuo contract listing requires another attempt",
                ),
                delay,
            ),
            Err(QiyuesuoFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                ListContractsOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "qiyuesuo",
                    "listContracts",
                    "Qiyuesuo contract listing could not be completed",
                )),
            ),
        }
    }
}
/// Bind listContracts to its typed Step input and branches.
pub fn new_list_contracts_step<I>(
    config: QueryStepConfig<I, ListContractsOperation>,
) -> Result<QueryStep<I, ListContractsOperation>, ValidationError> {
    if config.connection.provider != "qiyuesuo" {
        return Err(ValidationError::new("Qiyuesuo connection provider differs"));
    }
    QueryStep::new(config)
}
enum QiyuesuoFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl QiyuesuoFailure {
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
    fn list_page(
        &self,
        call: &Call<'_>,
        input: &ListContractsInput,
    ) -> Result<ListContractsOutput, QiyuesuoFailure> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| QiyuesuoFailure::invalid_credentials())?;
        let id = keys.app_token.reveal();
        let secret = keys.app_secret.reveal();
        if [id, secret].iter().any(|key| {
            key.is_empty() || key.len() > 512 || !key.bytes().all(|b| (33..=126).contains(&b))
        }) {
            return Err(QiyuesuoFailure::invalid_credentials());
        }
        let offset = input.offset;
        let limit = if input.limit == 0 { 20 } else { input.limit };
        if !(0..=1000000).contains(&offset) || !(1..=100).contains(&limit) {
            return Err(QiyuesuoFailure::Branch("defect", FailureKind::Validation));
        }
        let (timestamp, nonce) =
            (self.signing_values)().ok_or_else(QiyuesuoFailure::unavailable)?;
        let signature = format!(
            "{:x}",
            Md5::digest(format!("{id}{secret}{timestamp}{nonce}").as_bytes())
        );
        let request = ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/v2/contract/list?selectLimit={limit}&selectOffset={offset}",
                self.base_url
            ),
        )
        .header("Accept", "application/json")
        .header("X-Qys-Open-Accesstoken", id)
        .header("X-Qys-Open-Nonce", nonce)
        .header("X-Qys-Open-Timestamp", timestamp.to_string())
        .header("X-Qys-Open-Signature", signature);
        decode_page(&self.fetch(&request)?, offset, limit)
    }
    fn fetch(&self, request: &ProviderHttpRequest) -> Result<ProviderFields, QiyuesuoFailure> {
        let mut response = self
            .http
            .send_traced(request)
            .map_err(|_| QiyuesuoFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            429 => return Err(QiyuesuoFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(QiyuesuoFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    QiyuesuoFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => QiyuesuoFailure::unavailable(),
            })?;
        match response.status() {
            200 => {}
            status => {
                return Err(QiyuesuoFailure::Branch(
                    "providerRejected",
                    match status {
                        401 | 440 | 441 | 442 | 446 => FailureKind::Authentication,
                        403 | 449 => FailureKind::Authorization,
                        _ => FailureKind::ProviderRejection,
                    },
                ));
            }
        }
        let wire = serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| QiyuesuoFailure::protocol())?;
        Ok(wire)
    }
}
fn decode_page(
    wire: &ProviderFields,
    offset: i64,
    limit: i64,
) -> Result<ListContractsOutput, QiyuesuoFailure> {
    let invalid = QiyuesuoFailure::protocol;
    let code: String = default_field(wire, "responsecode")?;
    if code.is_empty() {
        return Err(invalid());
    }
    let result: ProviderFields = default_field(wire, "result")?;
    let total_count: i64 = default_field(&result, "totalcount")?;
    let rows: Option<Vec<Option<ProviderFields>>> = result.optional("list").ok_or_else(invalid)?;
    let mut contracts = Vec::new();
    if let Some(rows) = &rows {
        for row in rows {
            let empty = ProviderFields::default();
            let row = row.as_ref().unwrap_or(&empty);
            let status: String = default_field(row, "status")?;
            let raw: Option<Box<serde_json::value::RawValue>> =
                row.optional("id").ok_or_else(invalid)?;
            let mut id = String::new();
            if let Some(raw) = raw {
                id = if raw.get().starts_with('"') {
                    serde_json::from_str(raw.get()).map_err(|_| invalid())?
                } else {
                    raw.get().to_owned()
                };
                if id.trim() != id
                    || !matches!(id.as_bytes().first(), Some(b'-' | b'0'..=b'9'))
                    || serde_json::from_str::<Box<serde_json::value::RawValue>>(&id).is_err()
                {
                    return Err(invalid());
                }
            }
            if code != "00000000" {
                continue;
            }
            if id.parse::<i64>().ok().filter(|i| *i > 0).is_none()
                || !matches!(
                    status.as_str(),
                    "DRAFT"
                        | "RECALLED"
                        | "SIGNING"
                        | "REJECTED"
                        | "COMPLETE"
                        | "EXPIRED"
                        | "FILLING"
                        | "INVALIDING"
                        | "INVALIDED"
                        | "FORCE_END"
                )
            {
                return Err(invalid());
            }
            contracts.push(ContractSummary { id, status });
        }
    }
    match code.as_str() {
        "00000000" => {}
        "11990006" => return Err(QiyuesuoFailure::Retry(FailureKind::RateLimit, 0.0)),
        "21990001" => return Err(QiyuesuoFailure::unavailable()),
        code => {
            return Err(QiyuesuoFailure::Branch(
                "providerRejected",
                match code {
                    "11990009" | "11990440" | "11990441" | "11990442" | "11990446" | "11990448" => {
                        FailureKind::Authentication
                    }
                    "14990002" | "14990021" | "11990403" | "11990449" => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
            ));
        }
    }
    let end = offset + contracts.len() as i64;
    if rows.is_none()
        || contracts.len() > limit as usize
        || total_count < end
        || (end < total_count && (contracts.is_empty() || end > 1000000))
    {
        return Err(invalid());
    }
    Ok(ListContractsOutput {
        contracts,
        total_count,
        next_offset: if end < total_count { end } else { 0 },
    })
}
fn default_field<T: serde::de::DeserializeOwned + Default>(
    wire: &ProviderFields,
    key: &str,
) -> Result<T, QiyuesuoFailure> {
    wire.optional(key)
        .map(Option::unwrap_or_default)
        .ok_or_else(QiyuesuoFailure::protocol)
}
