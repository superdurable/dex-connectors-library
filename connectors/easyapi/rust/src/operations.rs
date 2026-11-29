// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::EasyAPIFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::collections::BTreeMap;
use std::{sync::Arc, time::SystemTime};

/// Read the approved metadata for one EasyAPI shop.
pub struct QueryShopOperation(pub(crate) Arc<Client>);

impl Query for QueryShopOperation {
    type Input = QueryShopInput;
    type Output = ShopResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryShop::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !matches!(input.tax_number.len(), 15 | 17..=20)
            || !input
                .tax_number
                .bytes()
                .all(|c| c.is_ascii_uppercase() || c.is_ascii_digit())
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "EasyAPI tax number is invalid",
            );
        }
        let credentials = match self.0.credentials.resolve(call) {
            Ok(keys)
                if valid_credential(keys.app_key.reveal())
                    && valid_credential(keys.app_secret.reveal()) =>
            {
                keys
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "EasyAPI credentials are unavailable or invalid",
                );
            }
        };
        let query = providerhttp::encode_query_values(&BTreeMap::from([
            (
                "appKey".to_owned(),
                vec![credentials.app_key.reveal().to_owned()],
            ),
            (
                "appSecret".to_owned(),
                vec![credentials.app_secret.reveal().to_owned()],
            ),
            ("taxNumber".to_owned(), vec![input.tax_number.clone()]),
        ]));
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}/shop/query?{query}", self.0.base_url),
        )
        .header("Accept", "application/json");
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "EasyAPI shop request failed",
                    0.0,
                );
            }
        };
        let status = response.status();
        match status {
            408 | 429 | 500.. => {
                let delay = providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                );
                return if status == 429 {
                    retry(
                        FailureKind::RateLimit,
                        "EasyAPI rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "EasyAPI shop service is temporarily unavailable",
                        delay,
                    )
                };
            }
            _ => {}
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "EasyAPI response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "EasyAPI response was interrupted",
                    0.0,
                );
            }
        };
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                400 | 404 | 412 => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            };
            return failed("providerRejected", kind, "EasyAPI rejected company query");
        }
        match decode_shop(&body) {
            Some(Some(shop))
                if [
                    credentials.app_key.reveal(),
                    credentials.app_secret.reveal(),
                    input.tax_number.as_str(),
                ]
                .iter()
                .any(|value| shop.name.contains(value) || shop.end_time.contains(value)) =>
            {
                failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "EasyAPI returned private data in company metadata",
                )
            }
            Some(Some(shop)) => QueryAttempt::branch("found", shop, Receipt::default(), None),
            Some(None) => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "EasyAPI rejected company query",
            ),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "EasyAPI returned invalid company data",
            ),
        }
    }
}
/// Bind the shop query to its manifest retry defaults and application branches.
pub fn new_query_shop_step<I>(
    config: QueryStepConfig<I, QueryShopOperation>,
) -> Result<QueryStep<I, QueryShopOperation>, ValidationError> {
    if config.connection.provider != "easyapi" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_shop(body: &[u8]) -> Option<Option<ShopResult>> {
    let fields: EasyAPIFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = fields.optional::<i64>("code").ok()??;
    let company = fields
        .optional::<EasyAPIFields>("content")
        .ok()?
        .unwrap_or_default();
    let id = company.optional::<i64>("shopid").ok()?.unwrap_or_default();
    let name = company.optional::<String>("name").ok()?.unwrap_or_default();
    let state = company.optional::<i64>("apistate").ok()?;
    let end_time = company
        .optional::<String>("endtime")
        .ok()?
        .unwrap_or_default();
    if code != 1 {
        return Some(None);
    }
    let state = state?;
    if id <= 0
        || name.is_empty()
        || name.len() > 256
        || !(-1..=1).contains(&state)
        || end_time.len() > 32
    {
        return None;
    }
    Some(Some(ShopResult {
        shop_id: id,
        name,
        api_state: state,
        end_time,
    }))
}
fn valid_credential(value: &str) -> bool {
    !value.is_empty() && value.len() <= 2048 && value.trim() == value
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ShopResult> {
    QueryAttempt::branch(
        branch,
        ShopResult::default(),
        Receipt::default(),
        Some(Failure::new(kind, "easyapi", "queryShop", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ShopResult> {
    QueryAttempt::retry(Failure::new(kind, "easyapi", "queryShop", message), delay)
}
