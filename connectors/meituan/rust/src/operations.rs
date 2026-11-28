// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, generated_definitions, models::*, provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use sha1::{Digest, Sha1};
use std::{
    collections::BTreeMap,
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Read a delivery order's current status using a signed Meituan request.
pub struct QueryOrderStatusOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl QueryOrderStatusOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_clock(client, SystemTime::now)
    }
    /// Bind the clock used to timestamp the signed request.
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
    type Output = OrderStatusResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryOrderStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<OrderStatusResult> {
        if input.delivery_id <= 0 || !valid_order_id(&input.meituan_order_id) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Meituan delivery order identifiers are invalid",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(c) if valid_key(&c.app_key) && valid_key(c.secret.reveal()) => c,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Meituan delivery credentials unavailable",
                );
            }
        };
        let Ok(seconds) = (self.clock)().duration_since(UNIX_EPOCH) else {
            return retry(FailureKind::Availability, 0.0);
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/api/order/status/query", self.client.endpoint),
        )
        .header("Accept", "application/json")
        .header(
            "Content-Type",
            "application/x-www-form-urlencoded; charset=UTF-8",
        )
        .body(signed_form(input, &credentials, seconds.as_secs()).into_bytes());
        let Ok(mut response) = self.client.http.send_traced(&request) else {
            return retry(FailureKind::Availability, 0.0);
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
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
                        "Meituan response exceeded the configured limit",
                    );
                }
                Err(_) => return retry(FailureKind::Availability, 0.0),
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
                &format!("Meituan rejected HTTP {status}"),
            );
        }
        let decoded = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&bytes))
            .ok()
            .and_then(|row| decode(input, &row, delay));
        decoded.unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Meituan returned an invalid order status",
            )
        })
    }
}
fn valid_key(key: &str) -> bool {
    (1..=2048).contains(&key.len()) && key.trim() == key
}
fn valid_order_id(id: &str) -> bool {
    (1..=32).contains(&id.len()) && id.bytes().all(|c| (0x21..=0x7e).contains(&c))
}
fn signed_form(input: &QueryOrderStatusInput, credentials: &Credentials, seconds: u64) -> String {
    let mut fields = BTreeMap::from([
        ("appkey", credentials.app_key.clone()),
        ("delivery_id", input.delivery_id.to_string()),
        ("mt_peisong_id", input.meituan_order_id.clone()),
        ("timestamp", seconds.to_string()),
        ("version", "1.0".into()),
    ]);
    let mut signed = credentials.secret.reveal().to_string();
    for (name, value) in &fields {
        signed.push_str(name);
        signed.push_str(value);
    }
    fields.insert("sign", hex::encode(Sha1::digest(signed.as_bytes())));
    let form = fields
        .into_iter()
        .map(|(k, v)| (k.to_owned(), vec![v]))
        .collect();
    providerhttp::encode_query_values(&form)
}
fn field<T: serde::de::DeserializeOwned>(row: &ProviderFields, name: &str) -> Option<Option<T>> {
    row.0
        .get(name)
        .map(|raw| serde_json::from_str(raw.get()).ok())
        .unwrap_or(Some(None))
}
fn decode(
    input: &QueryOrderStatusInput,
    row: &ProviderFields,
    delay: f64,
) -> Option<QueryAttempt<OrderStatusResult>> {
    let code = field::<i64>(row, "code")??;
    let data = field::<ProviderFields>(row, "data")?.unwrap_or_default();
    let delivery_id = field::<i64>(&data, "delivery_id")?.unwrap_or_default();
    let meituan_order_id = field::<String>(&data, "mt_peisong_id")?.unwrap_or_default();
    let merchant_order_id = field::<String>(&data, "order_id")?.unwrap_or_default();
    let status = field::<i64>(&data, "status")?;
    let operated_at = field::<i64>(&data, "operate_time")?.unwrap_or_default();
    if code == 11 {
        return Some(retry(FailureKind::RateLimit, delay));
    }
    if code != 0 {
        return Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Meituan rejected order query",
        ));
    }
    let status = status?;
    if delivery_id != input.delivery_id
        || meituan_order_id != input.meituan_order_id
        || !valid_order_id(&merchant_order_id)
        || !matches!(status, 0 | 20 | 30 | 50 | 99)
        || operated_at <= 0
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        OrderStatusResult {
            delivery_id,
            meituan_order_id,
            merchant_order_id,
            status,
            operated_at,
        },
        Receipt::default(),
        None,
    ))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<OrderStatusResult> {
    QueryAttempt::branch(
        branch,
        OrderStatusResult::default(),
        Receipt::default(),
        Some(Failure::new(kind, "meituan", "queryOrderStatus", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<OrderStatusResult> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "meituan",
            "queryOrderStatus",
            "Meituan order request must be retried",
        ),
        delay,
    )
}
/// Bind a found branch and optional business outcomes to the Meituan connection.
pub fn new_query_order_status_step<I>(
    config: QueryStepConfig<I, QueryOrderStatusOperation>,
) -> Result<QueryStep<I, QueryOrderStatusOperation>, ValidationError> {
    if config.connection.provider != "meituan" {
        return Err(ValidationError::new("Meituan provider differs"));
    }
    QueryStep::new(config)
}
