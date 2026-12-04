// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read basic listing metadata for selected A-share companies.
pub struct ListStockCompaniesOperation(pub(crate) Arc<Client>);
impl Query for ListStockCompaniesOperation {
    type Input = ListStockCompaniesInput;
    type Output = ListStockCompaniesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListStockCompanies::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "lixinger", "listStockCompanies", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                ListStockCompaniesOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Lixinger request failed"), delay);
        let mut requested = std::collections::HashSet::new();
        if !(1..=100).contains(&input.stock_codes.len())
            || !input.stock_codes.iter().all(|code| {
                code.len() == 6
                    && code.bytes().all(|c| c.is_ascii_digit())
                    && requested.insert(code.as_str())
            })
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Expected distinct six-digit stock codes",
            );
        }
        let token = match self.0.token(call) {
            Ok(token) => token,
            Err(kind) => return failed("defect", kind, "Lixinger API key unavailable"),
        };
        let mut response = match self.0.lookup(input, token.reveal()) {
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
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Lixinger rejected the lookup",
            );
        }
        let Some((code, companies)) = decode_companies(&body) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            );
        };
        if code != 1 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Lixinger rejected the company lookup",
            );
        }
        let Some(companies) = companies else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Missing company data",
            );
        };
        if companies.len() > requested.len() {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid company count",
            );
        }
        for company in &companies {
            if !requested.remove(company.stock_code.as_str())
                || company.name.is_empty()
                || company.name.len() > 512
                || company.listing_status.len() > 128
                || !matches!(company.exchange.as_str(), "sh" | "sz" | "bj")
            {
                return failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid company metadata",
                );
            }
            if [
                &company.stock_code,
                &company.name,
                &company.exchange,
                &company.listing_status,
            ]
            .iter()
            .any(|field| field.contains(token.reveal()))
            {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Lixinger returned the connection credential",
                );
            }
        }
        QueryAttempt::branch(
            "listed",
            ListStockCompaniesOutput { companies },
            Receipt::default(),
            None,
        )
    }
}
/// Bind the listStockCompanies Query to the provider connection and its branch targets.
pub fn new_list_stock_companies_step<Input>(
    config: QueryStepConfig<Input, ListStockCompaniesOperation>,
) -> Result<QueryStep<Input, ListStockCompaniesOperation>, ValidationError> {
    if config.connection.provider != "lixinger" {
        return Err(ValidationError::new("Lixinger provider differs"));
    }
    QueryStep::new(config)
}

fn decode_companies(body: &[u8]) -> Option<(i64, Option<Vec<StockCompany>>)> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = member::<i64>(&wire, "code").ok()??;
    let rows = member::<Vec<Option<ProviderFields>>>(&wire, "data").ok()?;
    let companies = match rows {
        None => None,
        Some(rows) => Some(
            rows.into_iter()
                .map(|row| {
                    let fields = row.unwrap_or_default();
                    Some(StockCompany {
                        stock_code: member(&fields, "stockcode").ok()?.unwrap_or_default(),
                        name: member(&fields, "name").ok()?.unwrap_or_default(),
                        exchange: member(&fields, "exchange").ok()?.unwrap_or_default(),
                        listing_status: member(&fields, "listingstatus").ok()?.unwrap_or_default(),
                    })
                })
                .collect::<Option<Vec<_>>>()?,
        ),
    };
    Some((code, companies))
}

fn member<T: serde::de::DeserializeOwned>(
    fields: &ProviderFields,
    name: &str,
) -> Result<Option<T>, serde_json::Error> {
    match fields.0.get(name) {
        Some(value) => serde_json::from_str(value.get()),
        None => Ok(None),
    }
}
