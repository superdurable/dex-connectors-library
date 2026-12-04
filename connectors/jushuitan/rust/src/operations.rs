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

/// Read one page of enabled shops using signed Jushuitan requests.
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
        if input.page_index < 1 || !(1..=100).contains(&input.page_size) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid shop page selection",
            );
        }
        let page_size = input.page_size;
        let credentials = match self.client.credentials.resolve(call) {
            Ok(c)
                if valid_key(c.app_key.reveal())
                    && valid_key(c.app_secret.reveal())
                    && valid_key(c.access_token.reveal()) =>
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
        let Ok(seconds) = (self.clock)().duration_since(UNIX_EPOCH) else {
            return retry(FailureKind::Availability, 0.0);
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://openapi.jushuitan.com/open/shops/query",
        )
        .header("Accept", "application/json")
        .header(
            "Content-Type",
            "application/x-www-form-urlencoded;charset=UTF-8",
        )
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
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return failed(
                "providerRejected",
                kind,
                &format!("Provider rejected HTTP {status}"),
            );
        }
        let bytes =
            match providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes) {
                Ok(bytes) => bytes,
                Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                    return failed(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Jushuitan response exceeded the configured limit",
                    );
                }
                Err(_) => return retry(FailureKind::Availability, 0.0),
            };
        let decoded = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&bytes))
            .ok()
            .and_then(|row| decode(input, &row));
        decoded.unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Jushuitan returned an invalid shop page",
            )
        })
    }
}
fn valid_key(key: &str) -> bool {
    (1..=1024).contains(&key.len()) && key.bytes().all(|b| (33..=126).contains(&b))
}
fn signed_form(
    input: &ListShopsInput,
    page_size: i64,
    credentials: &Credentials,
    seconds: u64,
) -> String {
    let business = format!(
        r#"{{"page_index":{},"page_size":{}}}"#,
        input.page_index, page_size
    );
    let mut fields = BTreeMap::from([
        ("access_token", credentials.access_token.reveal().to_owned()),
        ("app_key", credentials.app_key.reveal().to_owned()),
        ("biz", business),
        ("charset", "utf-8".into()),
        ("timestamp", seconds.to_string()),
        ("version", "2".into()),
    ]);
    let mut signed = credentials.app_secret.reveal().to_owned();
    for (key, value) in &fields {
        signed.push_str(key);
        signed.push_str(value);
    }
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
fn decode(input: &ListShopsInput, row: &ProviderFields) -> Option<QueryAttempt<ListShopsOutput>> {
    let code = field::<i64>(row, "code")??;
    let data = field::<ProviderFields>(row, "data")?.unwrap_or_default();
    let index = field::<i64>(&data, "page_index")?;
    let size = field::<i64>(&data, "page_size")?;
    let next = field::<bool>(&data, "has_next")?;
    let rows = field::<Vec<Option<ProviderFields>>>(&data, "datas")?;
    let mut shops = Vec::new();
    if let Some(rows) = &rows {
        for shop in rows {
            let empty = ProviderFields::default();
            let item = shop.as_ref().unwrap_or(&empty);
            let id = field::<i64>(item, "shop_id")?;
            let name = field::<String>(item, "shop_name")?.unwrap_or_default();
            let site = field::<String>(item, "shop_site")?.unwrap_or_default();
            if code == 0 {
                let shop_id = id.filter(|id| *id > 0)?;
                if name.is_empty() {
                    return None;
                }
                shops.push(Shop {
                    shop_id,
                    name,
                    site,
                });
            }
        }
    }
    match code {
        199 | 200 => return Some(retry(FailureKind::RateLimit, 0.0)),
        150 => return Some(retry(FailureKind::Availability, 0.0)),
        0 => {}
        _ => {
            return Some(failed(
                "providerRejected",
                match code {
                    100 => FailureKind::Authentication,
                    110 | 190 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "Jushuitan rejected shop query",
            ));
        }
    }
    let page_index = index?;
    let page_size = size?;
    let has_next = next?;
    if rows.is_none() || page_index != input.page_index || !(1..=100).contains(&page_size) {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        ListShopsOutput {
            page_index,
            page_size,
            has_next,
            shops,
        },
        Receipt::default(),
        None,
    ))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListShopsOutput> {
    QueryAttempt::branch(
        branch,
        ListShopsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "jushuitan", "listShops", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<ListShopsOutput> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "jushuitan",
            "listShops",
            "Jushuitan shop request must be retried",
        ),
        delay,
    )
}
/// Bind a found branch and optional business outcomes to the Jushuitan connection.
pub fn new_list_shops_step<I>(
    config: QueryStepConfig<I, ListShopsOperation>,
) -> Result<QueryStep<I, ListShopsOperation>, ValidationError> {
    if config.connection.provider != "jushuitan" {
        return Err(ValidationError::new("Jushuitan provider differs"));
    }
    QueryStep::new(config)
}
