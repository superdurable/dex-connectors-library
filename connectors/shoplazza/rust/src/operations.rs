// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ShoplazzaFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};

use std::{sync::Arc, time::SystemTime};

/// Read the connected store’s identity and billing currency.
pub struct GetShopOperation(pub(crate) Arc<Client>);
impl Query for GetShopOperation {
    type Input = GetShopInput;
    type Output = GetShopOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetShop::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.0.resolve_token(call) {
            Ok(token) => token,
            Err(msg) => return failed("defect", FailureKind::Authentication, msg),
        };
        let mut response = match self.0.send(&token) {
            Ok(response) => response,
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
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Provider rejected the store query",
            );
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Store response exceeded byte limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        let Some(shop) = decode(&body) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid store metadata",
            );
        };
        if [&shop.name, &shop.domain, &shop.currency]
            .iter()
            .any(|v| v.contains(token.reveal()))
        {
            return failed(
                "defect",
                FailureKind::Authentication,
                "Provider returned the connection credential",
            );
        }
        QueryAttempt::branch("found", shop, Receipt::default(), None)
    }
}
/// Bind the getShop query to its connection and branch targets.
pub fn new_get_shop_step<I>(
    config: QueryStepConfig<I, GetShopOperation>,
) -> Result<QueryStep<I, GetShopOperation>, ValidationError> {
    if config.connection.provider != "shoplazza" {
        return Err(ValidationError::new(
            "Shoplazza connection provider differs",
        ));
    }
    QueryStep::new(config)
}

fn decode(body: &[u8]) -> Option<GetShopOutput> {
    let root: ShoplazzaFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    root.optional::<String>("code").ok()?;
    root.optional::<String>("message").ok()?;
    let data: ShoplazzaFields = root.optional("data").ok()??;
    let id: i64 = data.optional("id").ok()??;
    let name: String = data.optional("name").ok()??;
    let domain: String = data.optional("domain").ok()??;
    let currency: String = data.optional("currency").ok()??;
    if id <= 0 || name.trim().is_empty() || domain.trim().is_empty() || currency.len() != 3 {
        return None;
    }
    Some(GetShopOutput {
        id,
        name,
        domain,
        currency,
    })
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetShopOutput> {
    QueryAttempt::branch(
        branch,
        GetShopOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "shoplazza", "getShop", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<GetShopOutput> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "shoplazza",
            "getShop",
            "Store metadata temporarily unavailable",
        ),
        delay,
    )
}
