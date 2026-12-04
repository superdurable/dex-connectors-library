// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, GetWaybillBalanceInput, GetWaybillBalanceOutput, generated_definitions,
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use md5::{Digest, Md5};
use std::{sync::Arc, time::SystemTime};

/// Reads the authorized Yunda Baima account using application credentials.
pub struct GetWaybillBalanceOperation(pub(crate) Arc<Client>);
impl Query for GetWaybillBalanceOperation {
    type Input = GetWaybillBalanceInput;
    type Output = GetWaybillBalanceOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetWaybillBalance::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.waybill_balance(call) {
            Ok(balance) => QueryAttempt::branch("found", balance, Receipt::default(), None),
            Err(YundaFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "yunda",
                    "getWaybillBalance",
                    "Yunda balance query requires another attempt",
                ),
                delay,
            ),
            Err(YundaFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                GetWaybillBalanceOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "yunda",
                    "getWaybillBalance",
                    "Yunda balance query could not be completed",
                )),
            ),
        }
    }
}
/// Bind getWaybillBalance to its typed Step input and branches.
pub fn new_get_waybill_balance_step<I>(
    config: QueryStepConfig<I, GetWaybillBalanceOperation>,
) -> Result<QueryStep<I, GetWaybillBalanceOperation>, ValidationError> {
    if config.connection.provider != "yunda" {
        return Err(ValidationError::new("Yunda connection provider differs"));
    }
    QueryStep::new(config)
}
enum YundaFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl YundaFailure {
    fn protocol() -> Self {
        Self::Branch("invalidResponse", FailureKind::Protocol)
    }
    fn transport() -> Self {
        Self::Retry(FailureKind::Availability, 0.0)
    }
    fn invalid_credentials() -> Self {
        Self::Branch("defect", FailureKind::Authentication)
    }
}
impl Client {
    fn waybill_balance(&self, call: &Call<'_>) -> Result<GetWaybillBalanceOutput, YundaFailure> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| YundaFailure::invalid_credentials())?;
        if [
            &keys.app_key,
            &keys.app_secret,
            &keys.partner_id,
            &keys.baima_secret,
        ]
        .iter()
        .any(|key| {
            let value = key.reveal();
            value.is_empty()
                || value.len() > 1024
                || value.trim() != value
                || value.bytes().any(|b| b < 32 || b == 127)
        }) {
            return Err(YundaFailure::invalid_credentials());
        }
        #[derive(serde::Serialize)]
        struct BalanceRequest<'a> {
            appid: &'a str,
            partner_id: &'a str,
            secret: &'a str,
            #[serde(rename = "type")]
            waybill_type: &'a str,
        }
        let payload = serde_json::to_string(&BalanceRequest {
            appid: keys.app_key.reveal(),
            partner_id: keys.partner_id.reveal(),
            secret: keys.baima_secret.reveal(),
            waybill_type: "common",
        })
        .expect("string fields are JSON serializable")
        .replace('&', "\\u0026")
        .replace('<', "\\u003c")
        .replace('>', "\\u003e")
        .replace('\u{2028}', "\\u2028")
        .replace('\u{2029}', "\\u2029");
        let signature = Md5::new()
            .chain_update(payload.as_bytes())
            .chain_update(b"_")
            .chain_update(keys.app_secret.reveal())
            .finalize();
        let request = ProviderHttpRequest::new(
            "POST",
            "https://openapi.yundaex.com/openapi-api/v1/accountOrder/searchCount",
        )
        .header("Content-Type", "application/json")
        .header("Accept", "application/json")
        .header("App-Key", keys.app_key.reveal())
        .header("Sign", format!("{signature:x}"))
        .header("Req-Time", (self.timestamp_millis)().to_string())
        .body(payload.into_bytes());
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| YundaFailure::transport())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            200 => {}
            429 => return Err(YundaFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(YundaFailure::Retry(FailureKind::Availability, delay)),
            _ => {
                return Err(YundaFailure::Branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                ));
            }
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    YundaFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => YundaFailure::transport(),
            })?;
        let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| YundaFailure::protocol())?;
        let code: String = wire.value("code").ok_or_else(YundaFailure::protocol)?;
        let result: bool = wire.value("result").ok_or_else(YundaFailure::protocol)?;
        let data: ProviderFields = field(&wire, "data")?;
        let status: String = field(&data, "status")?;
        let free: String = field(&data, "free_num")?;
        let paid: String = field(&data, "remain_num")?;
        if code == "7777" {
            return Err(YundaFailure::Retry(FailureKind::Availability, delay));
        }
        if code != "0000" || !result {
            return Err(YundaFailure::Branch(
                "providerRejected",
                FailureKind::ProviderRejection,
            ));
        }
        if status != "1" {
            return Err(YundaFailure::protocol());
        }
        Ok(GetWaybillBalanceOutput {
            free_count: count(&free)?,
            paid_count: count(&paid)?,
        })
    }
}
fn field<T: serde::de::DeserializeOwned + Default>(
    object: &ProviderFields,
    key: &str,
) -> Result<T, YundaFailure> {
    object
        .optional(key)
        .map(Option::unwrap_or_default)
        .ok_or_else(YundaFailure::protocol)
}
fn count(value: &str) -> Result<i64, YundaFailure> {
    if value.len() > 19 {
        return Err(YundaFailure::protocol());
    }
    value
        .parse::<i64>()
        .ok()
        .filter(|n| *n >= 0)
        .ok_or_else(YundaFailure::protocol)
}
