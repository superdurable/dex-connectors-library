// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, generated_definitions, models::*, provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use md5::{Digest, Md5};
use std::{sync::Arc, time::SystemTime};

/// Read a recharge order's current status using a signed Feihan request.
pub struct QueryRechargeOrderOperation {
    client: Arc<Client>,
}

impl QueryRechargeOrderOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self { client }
    }
}
impl Query for QueryRechargeOrderOperation {
    type Input = QueryRechargeOrderInput;
    type Output = RechargeOrderResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryRechargeOrder::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<RechargeOrderResult> {
        let order = &input.merchant_order_id;
        if order.is_empty()
            || order.len() > 64
            || !order.bytes().all(|b| (0x21..=0x7e).contains(&b))
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Feihan merchant order ID is invalid",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(c)
                if (2..=32).contains(&c.project_id.len())
                    && c.project_id.starts_with('A')
                    && c.project_id
                        .bytes()
                        .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit())
                    && valid_secret(c.password.reveal())
                    && valid_secret(c.key_str.reveal()) =>
            {
                c
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Feihan credentials are unavailable or invalid",
                );
            }
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/queryOrderInfo.do", self.client.endpoint),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/x-www-form-urlencoded")
        .body(signed_form(order, &credentials).into_bytes());
        let Ok(mut response) = self.client.http.send_traced(&request) else {
            return retry(
                FailureKind::Availability,
                0.0,
                "Feihan order request failed",
            );
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(
                FailureKind::RateLimit,
                delay,
                "Feihan rate limited order query",
            );
        }
        if status == 408 || status >= 500 {
            return retry(
                FailureKind::Availability,
                delay,
                "Feihan order API is temporarily unavailable",
            );
        }
        let bytes =
            match providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes) {
                Ok(bytes) => bytes,
                Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                    return failed(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Feihan response exceeded the configured limit",
                    );
                }
                Err(_) => {
                    return retry(
                        FailureKind::Availability,
                        0.0,
                        "Feihan order response was interrupted",
                    );
                }
            };
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    400 | 404 | 412 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
                &format!("Feihan rejected order query with HTTP {status}"),
            );
        }
        let decoded = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&bytes))
            .ok()
            .and_then(|row| decode(order, &row));
        decoded.unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Feihan returned an invalid order response",
            )
        })
    }
}
fn valid_secret(value: &str) -> bool {
    (1..=2048).contains(&value.len()) && value.trim() == value
}
fn signed_form(order: &str, credentials: &Credentials) -> String {
    let password_hash = hex::encode(Md5::digest(credentials.password.reveal().as_bytes()));
    let signature = hex::encode_upper(Md5::digest(
        format!(
            "{}{password_hash}{order}{}",
            credentials.project_id,
            credentials.key_str.reveal()
        )
        .as_bytes(),
    ));
    form_urlencoded::Serializer::new(String::new())
        .extend_pairs([
            ("format", "json"),
            ("md5_str", &signature),
            ("sporder_id", order),
            ("userid", &credentials.project_id),
            ("userpws", &password_hash),
            ("version", "6.0"),
        ])
        .finish()
        .replace('*', "%2A")
        .replace("%7E", "~")
}
fn field<T: serde::de::DeserializeOwned>(row: &ProviderFields, name: &str) -> Option<Option<T>> {
    row.0
        .get(name)
        .map(|raw| serde_json::from_str(raw.get()).ok())
        .unwrap_or(Some(None))
}
fn decode(order: &str, row: &ProviderFields) -> Option<QueryAttempt<RechargeOrderResult>> {
    let retcode = field::<String>(row, "retcode")??;
    let identifier = field::<String>(row, "sporder_id")?;
    let status = field::<i64>(row, "game_state")?;
    if retcode.is_empty() {
        return None;
    }
    if retcode != "1" {
        return Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Feihan rejected order query",
        ));
    }
    if identifier.as_deref() != Some(order) {
        return None;
    }
    let recharge_status = status?;
    match recharge_status {
        -1 => Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Feihan could not find the order; manual verification is required",
        )),
        0 | 1 | 9 => Some(QueryAttempt::branch(
            "found",
            RechargeOrderResult {
                merchant_order_id: order.to_owned(),
                recharge_status,
            },
            Receipt::default(),
            None,
        )),
        _ => None,
    }
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<RechargeOrderResult> {
    QueryAttempt::branch(
        branch,
        RechargeOrderResult::default(),
        Receipt::default(),
        Some(Failure::new(kind, "feihan", "queryRechargeOrder", message)),
    )
}
fn retry(kind: FailureKind, delay: f64, message: &str) -> QueryAttempt<RechargeOrderResult> {
    QueryAttempt::retry(
        Failure::new(kind, "feihan", "queryRechargeOrder", message),
        delay,
    )
}
/// Bind a found branch and optional business outcomes to the Feihan connection.
pub fn new_query_recharge_order_step<I>(
    config: QueryStepConfig<I, QueryRechargeOrderOperation>,
) -> Result<QueryStep<I, QueryRechargeOrderOperation>, ValidationError> {
    if config.connection.provider != "feihan" {
        return Err(ValidationError::new("Feihan provider differs"));
    }
    QueryStep::new(config)
}
