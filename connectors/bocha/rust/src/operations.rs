// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Search ranked public web pages.
pub struct SearchWebOperation(pub(crate) Arc<Client>);
impl Query for SearchWebOperation {
    type Input = SearchWebInput;
    type Output = SearchWebOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchWeb::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "bocha", "searchWeb", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                SearchWebOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| QueryAttempt::retry(failure(kind, "Bocha request failed"), delay);
        if input.query.trim().is_empty() || input.query.chars().count() > 256 {
            return failed("defect", FailureKind::Validation, "Invalid search input");
        }
        let token = match self.0.token(call) {
            Ok(token) => token,
            Err(kind) => return failed("defect", kind, "Bocha API key unavailable"),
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
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Bocha rejected the lookup",
            );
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
        let Some((code, rows)) = read_search_response(&body) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid search response",
            );
        };
        if code != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Bocha rejected the search",
            );
        }
        let Some(mut results) = rows else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Missing search results",
            );
        };
        if results.len() > 50 {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Too many search results",
            );
        }
        results.truncate(5);
        for page in &results {
            if page.title.is_empty()
                || page.title.len() > 500
                || page.snippet.len() > 2000
                || !valid_result_url(&page.url)
            {
                return failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid search result",
                );
            }
            if [&page.title, &page.url, &page.snippet]
                .iter()
                .any(|f| f.contains(token.reveal()))
            {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Provider returned the connection credential",
                );
            }
        }
        QueryAttempt::branch(
            "found",
            SearchWebOutput { results },
            Receipt::default(),
            None,
        )
    }
}
/// Bind the searchWeb Query to the provider connection and its branch targets.
pub fn new_search_web_step<Input>(
    config: QueryStepConfig<Input, SearchWebOperation>,
) -> Result<QueryStep<Input, SearchWebOperation>, ValidationError> {
    if config.connection.provider != "bocha" {
        return Err(ValidationError::new("Bocha provider differs"));
    }
    QueryStep::new(config)
}

fn read_search_response(body: &[u8]) -> Option<(i64, Option<Vec<WebResult>>)> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = member::<i64>(&wire, "code").ok()??;
    let data = member::<ProviderFields>(&wire, "data")
        .ok()?
        .unwrap_or_default();
    let pages = member::<ProviderFields>(&data, "webpages")
        .ok()?
        .unwrap_or_default();
    let rows = member::<Vec<Option<ProviderFields>>>(&pages, "value").ok()?;
    let rows = match rows {
        None => None,
        Some(rows) => Some(
            rows.into_iter()
                .map(|row| {
                    let fields = row.unwrap_or_default();
                    Some(WebResult {
                        title: member(&fields, "name").ok()?.unwrap_or_default(),
                        url: member(&fields, "url").ok()?.unwrap_or_default(),
                        snippet: member(&fields, "snippet").ok()?.unwrap_or_default(),
                    })
                })
                .collect::<Option<Vec<_>>>()?,
        ),
    };
    Some((code, rows))
}

fn valid_result_url(value: &str) -> bool {
    let Some((scheme, rest)) = value.split_once("://") else {
        return false;
    };
    let host = rest.split(['/', '?', '#']).next().unwrap_or_default();
    if !scheme.eq_ignore_ascii_case("https")
        || host.is_empty()
        || host.contains('@')
        || value.bytes().any(|b| b < 32 || b == 127)
    {
        return false;
    }
    let (resource, fragment) = rest.split_once('#').unwrap_or((rest, ""));
    let path = resource.split('?').next().unwrap_or_default();
    if !valid_escapes(path) || !valid_escapes(fragment) {
        return false;
    }
    // Go accepts numeric ports outside the range supported by the URL parser.
    let hostname = match host.rsplit_once(':') {
        Some((name, port)) if port.bytes().all(|byte| byte.is_ascii_digit()) => name,
        _ => host,
    };
    url::Url::parse(&format!("https://{hostname}")).is_ok_and(|url| url.has_host())
}
fn valid_escapes(path: &str) -> bool {
    for (index, byte) in path.bytes().enumerate() {
        if byte == b'%'
            && !path
                .as_bytes()
                .get(index + 1..index + 3)
                .is_some_and(|pair| pair.iter().all(u8::is_ascii_hexdigit))
        {
            return false;
        }
    }
    true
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
