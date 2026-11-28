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
use std::{
    collections::BTreeMap,
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Read a delivery order's current status using a signed Dada request.
pub struct QueryOrderStatusOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl QueryOrderStatusOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_clock(client, SystemTime::now)
    }
    /// Bind the clock used for request signatures and HTTP date retry delays.
    pub fn with_clock(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
        }
    }
}
impl Query for QueryOrderStatusOperation {
    type Input = QueryOrderStatusInput;
    type Output = OrderStatus;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryOrderStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<OrderStatus> {
        let order = &input.order_id;
        if order.is_empty()
            || order.len() > 128
            || order.trim() != order
            || order.bytes().any(|b| b < 32 || b == 127)
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Dada order ID is invalid",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(c)
                if valid_key(&c.app_key)
                    && valid_key(c.app_secret.reveal())
                    && (1..=20).contains(&c.source_id.len())
                    && c.source_id.bytes().all(|b| b.is_ascii_digit()) =>
            {
                c
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Dada credentials are unavailable or invalid",
                );
            }
        };
        let Ok(seconds) = (self.clock)().duration_since(UNIX_EPOCH) else {
            return retry(FailureKind::Transport, 0.0);
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/api/order/status/query", self.client.endpoint),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json; charset=utf-8")
        .body(envelope(order, &credentials, seconds.as_secs()).into_bytes());
        let Ok(mut response) = self.client.http.send_traced(&request) else {
            return retry(FailureKind::Transport, 0.0);
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        let bytes =
            match providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes) {
                Ok(bytes) => bytes,
                Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                    return failed(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Dada response exceeded the configured limit",
                    );
                }
                Err(_) => return retry(FailureKind::Transport, 0.0),
            };
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("Dada rejected HTTP {status}"),
            );
        }
        let decoded = serde_json::from_slice::<ProviderFields>(&bytes)
            .ok()
            .and_then(|row| decode(order, &row));
        decoded.unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Dada returned an invalid order status",
            )
        })
    }
}
fn valid_key(key: &str) -> bool {
    (1..=4096).contains(&key.len()) && key.bytes().all(|b| (0x21..=0x7e).contains(&b))
}
fn go_json(fields: BTreeMap<&str, &str>) -> String {
    serde_json::to_string(&fields)
        .expect("string map is serializable")
        .replace('&', "\\u0026")
        .replace('<', "\\u003c")
        .replace('>', "\\u003e")
        .replace('\u{2028}', "\\u2028")
        .replace('\u{2029}', "\\u2029")
}
fn envelope(order: &str, credentials: &Credentials, seconds: u64) -> String {
    let body = go_json(BTreeMap::from([("order_id", order)]));
    let time = seconds.to_string();
    let secret = credentials.app_secret.reveal();
    let signed = format!(
        "{secret}app_key{}body{body}formatjsonsource_id{}timestamp{time}v1.0{secret}",
        credentials.app_key, credentials.source_id
    );
    let signature = hex::encode_upper(Md5::digest(signed.as_bytes()));
    go_json(BTreeMap::from([
        ("app_key", credentials.app_key.as_str()),
        ("body", &body),
        ("format", "json"),
        ("signature", &signature),
        ("source_id", &credentials.source_id),
        ("timestamp", &time),
        ("v", "1.0"),
    ]))
}
fn field<T: serde::de::DeserializeOwned>(row: &ProviderFields, name: &str) -> Option<Option<T>> {
    row.0
        .get(name)
        .map(|raw| serde_json::from_str(raw.get()).ok())
        .unwrap_or(Some(None))
}
fn decode(order: &str, row: &ProviderFields) -> Option<QueryAttempt<OrderStatus>> {
    let status = field::<String>(row, "status")??;
    let code = field::<i64>(row, "code")??;
    let result = field::<ProviderFields>(row, "result")?.unwrap_or_default();
    let order_id = field::<String>(&result, "orderid")?.unwrap_or_default();
    let status_code = field::<i64>(&result, "statuscode")?.unwrap_or_default();
    let status_message = field::<String>(&result, "statusmsg")?.unwrap_or_default();
    if status == "fail" {
        return Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            &format!("Dada rejected code {code}"),
        ));
    }
    if status != "success"
        || code != 0
        || order_id != order
        || status_code == 0
        || status_message.is_empty()
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        OrderStatus {
            order_id,
            status_code,
            status_message,
        },
        Receipt::default(),
        None,
    ))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<OrderStatus> {
    QueryAttempt::branch(
        branch,
        OrderStatus::default(),
        Receipt::default(),
        Some(Failure::new(kind, "dada", "queryOrderStatus", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<OrderStatus> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "dada",
            "queryOrderStatus",
            "Dada order request must be retried",
        ),
        delay,
    )
}
/// Bind a found branch and optional business outcomes to the Dada connection.
pub fn new_query_order_status_step<I>(
    config: QueryStepConfig<I, QueryOrderStatusOperation>,
) -> Result<QueryStep<I, QueryOrderStatusOperation>, ValidationError> {
    if config.connection.provider != "dada" {
        return Err(ValidationError::new("Dada provider differs"));
    }
    QueryStep::new(config)
}
