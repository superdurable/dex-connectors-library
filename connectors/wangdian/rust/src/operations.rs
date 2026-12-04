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

/// Read one page of enabled shops using signed Wangdian requests.
pub struct ListShopsOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl ListShopsOperation {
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
impl Query for ListShopsOperation {
    type Input = ListShopsInput;
    type Output = ListShopsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListShops::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<ListShopsOutput> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(c)
                if valid_key(c.sid.reveal())
                    && valid_key(c.app_key.reveal())
                    && valid_key(c.app_secret.reveal()) =>
            {
                c
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Shop credentials unavailable",
                );
            }
        };
        let page_size = if input.page_size == 0 {
            30
        } else {
            input.page_size
        };
        if !(0..=1000000).contains(&input.page) || !(1..=100).contains(&page_size) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid shop page selection",
            );
        }
        let Ok(seconds) = (self.clock)().duration_since(UNIX_EPOCH) else {
            return retry(FailureKind::Availability, 0.0);
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://openapi.huice.com/openapi/shop.php",
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/x-www-form-urlencoded")
        .body(signed_form(input, page_size, &credentials, seconds.as_secs()).into_bytes());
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
                        "Wangdian response exceeded the configured limit",
                    );
                }
                Err(_) => return retry(FailureKind::Availability, 0.0),
            };
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authentication,
                _ => FailureKind::ProviderRejection,
            };
            return failed(
                "providerRejected",
                kind,
                &format!("Provider rejected HTTP {status}"),
            );
        }
        let decoded = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&bytes))
            .ok()
            .and_then(|row| decode(input, &row, page_size));
        decoded.unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Wangdian returned an invalid shop page",
            )
        })
    }
}
fn valid_key(key: &str) -> bool {
    (1..=2048).contains(&key.len()) && key.bytes().all(|b| (33..=126).contains(&b))
}
fn signed_form(
    input: &ListShopsInput,
    page_size: i64,
    credentials: &Credentials,
    seconds: u64,
) -> String {
    let mut fields = BTreeMap::from([
        ("sid", credentials.sid.reveal().to_owned()),
        ("appkey", credentials.app_key.reveal().to_owned()),
        ("page_no", input.page.to_string()),
        ("page_size", page_size.to_string()),
        ("timestamp", seconds.to_string()),
    ]);
    let signed = fields
        .iter()
        .map(|(k, v)| format!("{:02}-{k}:{:04}-{v}", k.len(), v.len()))
        .collect::<Vec<_>>()
        .join(";")
        + credentials.app_secret.reveal();
    fields.insert("sign", hex::encode(Md5::digest(signed.as_bytes())));
    providerhttp::encode_query_values(
        &fields
            .into_iter()
            .map(|(k, v)| (k.to_owned(), vec![v]))
            .collect(),
    )
}
fn field<T: serde::de::DeserializeOwned>(row: &ProviderFields, name: &str) -> Option<Option<T>> {
    row.0
        .get(name)
        .map(|raw| serde_json::from_str(raw.get()).ok())
        .unwrap_or(Some(None))
}
fn decode(
    input: &ListShopsInput,
    row: &ProviderFields,
    page_size: i64,
) -> Option<QueryAttempt<ListShopsOutput>> {
    let code = field::<i64>(row, "code")??;
    let rows = field::<Vec<Option<ProviderFields>>>(row, "shoplist")?;
    let total = field::<i64>(row, "total_count")?;
    let mut shops = Vec::new();
    if let Some(rows) = &rows {
        for shop in rows {
            let empty = ProviderFields::default();
            let item = shop.as_ref().unwrap_or(&empty);
            let number = field::<String>(item, "shop_no")?.unwrap_or_default();
            let name = field::<String>(item, "shop_name")?.unwrap_or_default();
            let platform_id = field::<i64>(item, "platform_id")?.unwrap_or_default();
            if code == 0 {
                let id = integer_text(item, "shop_id")?;
                let authorization_state = integer_text(item, "auth_state")?.parse::<i64>().ok()?;
                if !(1..=50).contains(&number.len())
                    || !(1..=128).contains(&name.len())
                    || platform_id < 0
                    || !(0..=3).contains(&authorization_state)
                {
                    return None;
                }
                shops.push(ShopSummary {
                    id,
                    number,
                    name,
                    platform_id,
                    authorization_state,
                });
            }
        }
    }
    match code {
        1012 | 1013 => return Some(retry(FailureKind::RateLimit, 0.0)),
        1020 | 1030 | 1040 | 1060 | 1200 | 1510 | 1520 | 1530 => {
            return Some(retry(FailureKind::Availability, 0.0));
        }
        0 => {}
        _ => {
            return Some(failed(
                "providerRejected",
                match code {
                    1090 | 1500 | 1600 | 1610 | 2080 | 2090 | 2100 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Wangdian rejected shop query",
            ));
        }
    }
    let total = total?;
    if rows.is_none() || total < 0 || shops.len() > page_size as usize {
        return None;
    }
    let next_page = if (input.page + 1) * page_size < total {
        if shops.is_empty() || input.page == 1000000 {
            return None;
        }
        input.page + 1
    } else {
        0
    };
    Some(QueryAttempt::branch(
        "listed",
        ListShopsOutput {
            shops,
            total,
            next_page,
        },
        Receipt::default(),
        None,
    ))
}
fn integer_text(row: &ProviderFields, name: &str) -> Option<String> {
    let raw = row.0.get(name)?.get();
    let text = if raw.starts_with('"') {
        serde_json::from_str(raw).ok()?
    } else {
        raw.to_owned()
    };
    ((1..=30).contains(&text.len()) && text.bytes().all(|b| b.is_ascii_digit())).then_some(text)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListShopsOutput> {
    QueryAttempt::branch(
        branch,
        ListShopsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "wangdian", "listShops", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<ListShopsOutput> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "wangdian",
            "listShops",
            "Wangdian shop request must be retried",
        ),
        delay,
    )
}
/// Bind the listed branch and optional business outcomes to the Wangdian connection.
pub fn new_list_shops_step<I>(
    config: QueryStepConfig<I, ListShopsOperation>,
) -> Result<QueryStep<I, ListShopsOperation>, ValidationError> {
    if config.connection.provider != "wangdian" {
        return Err(ValidationError::new("Wangdian provider differs"));
    }
    QueryStep::new(config)
}
