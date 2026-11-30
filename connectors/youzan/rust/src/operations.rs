// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the authorized shop identity.
pub struct GetShopBasicOperation(pub(crate) Arc<Client>);
impl Query for GetShopBasicOperation {
    type Input = GetShopBasicInput;
    type Output = ShopBasic;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetShopBasic::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "youzan", "getShopBasic", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                ShopBasic::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Youzan request failed"), delay);
        let mut response = match self.0.lookup(call) {
            Ok(r) => r,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Youzan access token",
                );
            }
            Err(kind) => return retry(kind, 0.0),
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
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Youzan rejected shop lookup",
            );
        }
        let Some((success, code, shop)) = decode(&body) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Youzan response",
            );
        };
        match success {
            Some(true)
                if code == 200
                    && shop
                        .as_ref()
                        .is_some_and(|s| s.shop_id > 0 && !s.name.is_empty()) =>
            {
                QueryAttempt::branch("found", shop.unwrap(), Receipt::default(), None)
            }
            None | Some(false) if code == 161400100 => retry(FailureKind::Availability, delay),
            Some(false) => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Youzan rejected shop lookup",
            ),
            _ => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Incomplete Youzan shop metadata",
            ),
        }
    }
}
/// Bind the getShopBasic Query to the provider connection and its branch targets.
pub fn new_get_shop_basic_step<Input>(
    config: QueryStepConfig<Input, GetShopBasicOperation>,
) -> Result<QueryStep<Input, GetShopBasicOperation>, ValidationError> {
    if config.connection.provider != "youzan" {
        return Err(ValidationError::new("Youzan provider differs"));
    }
    QueryStep::new(config)
}

fn decode(body: &[u8]) -> Option<(Option<bool>, i64, Option<ShopBasic>)> {
    let envelope: ProviderFields = serde_json::from_slice(body).ok()?;
    let success = match envelope.0.get("success").map(|v| v.get()) {
        None | Some("null") => None,
        Some(raw) => Some(serde_json::from_str::<bool>(raw).ok()?),
    };
    let code = number(&envelope, "code")?;
    text(&envelope, "message")?;
    let shop = match envelope.0.get("data").map(|v| v.get()) {
        None | Some("null") => None,
        Some(raw) => {
            let fields: ProviderFields = serde_json::from_str(raw).ok()?;
            Some(ShopBasic {
                shop_id: number(&fields, "sid")?,
                name: text(&fields, "name")?,
                logo: text(&fields, "logo")?,
                url: text(&fields, "url")?,
                role: number(&fields, "role")?,
                line_of_business: number(&fields, "line_of_business")?,
            })
        }
    };
    Some((success, code, shop))
}
fn number(fields: &ProviderFields, key: &str) -> Option<i64> {
    match fields.0.get(key).map(|v| v.get()) {
        None | Some("null") => Some(0),
        Some(raw) => serde_json::from_str(raw).ok(),
    }
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
