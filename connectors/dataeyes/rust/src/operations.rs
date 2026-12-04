// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read a public HTTPS page as Markdown.
pub struct ReadWebPageOperation(pub(crate) Arc<Client>);
impl Query for ReadWebPageOperation {
    type Input = ReadWebPageInput;
    type Output = ReadWebPageOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ReadWebPage::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "dataeyes", "readWebPage", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                ReadWebPageOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "DataEyes request failed"), delay);
        if !is_public_page_url(&input.url) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid public HTTPS page URL",
            );
        }
        let key = match self.0.reading_key(call) {
            Ok(key) => key,
            Err(kind) => return failed("defect", kind, "Connection credentials unavailable"),
        };
        let mut response = match self.0.read_page(&input.url, &key) {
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
        if status == 408 || status > 500 {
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
        let page = decode(&body);
        let code = page.as_ref().and_then(|p| p.code);
        let rejected = || {
            failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "DataEyes could not read this page",
            )
        };
        if status == 500 {
            return if matches!(code, Some(32000 | 32001 | 32003 | 32004)) {
                rejected()
            } else {
                retry(FailureKind::Availability, delay)
            };
        }
        match code {
            Some(32002 | 50001) => return retry(FailureKind::Availability, delay),
            Some(code) if code != 0 => return rejected(),
            _ => {}
        }
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "DataEyes rejected the read",
            );
        }
        if let Some(PageEnvelope {
            code: Some(0),
            title,
            markdown: Some(markdown),
        }) = page
            && title.len() <= 1000
            && markdown.len() <= 100000
            && !title.contains(key.reveal())
            && !markdown.contains(key.reveal())
        {
            return QueryAttempt::branch(
                "found",
                ReadWebPageOutput { title, markdown },
                Receipt::default(),
                None,
            );
        }
        failed(
            "invalidResponse",
            FailureKind::Protocol,
            "Invalid page content",
        )
    }
}
/// Bind the readWebPage Query to the provider connection and its branch targets.
pub fn new_read_web_page_step<Input>(
    config: QueryStepConfig<Input, ReadWebPageOperation>,
) -> Result<QueryStep<Input, ReadWebPageOperation>, ValidationError> {
    if config.connection.provider != "dataeyes" {
        return Err(ValidationError::new("DataEyes provider differs"));
    }
    QueryStep::new(config)
}

fn is_public_page_url(value: &str) -> bool {
    if value.len() > 2048
        || value.trim() != value
        || value.contains(['?', '#', '\\'])
        || value.bytes().any(|b| b.is_ascii_control())
    {
        return false;
    }
    let Some((_, path)) = value.split_once("://") else {
        return false;
    };
    let authority = path.split('/').next().unwrap_or("");
    if !authority.is_ascii() || authority.contains(['@', '%']) {
        return false;
    }
    if value.match_indices('%').any(|(i, _)| {
        !value
            .as_bytes()
            .get(i + 1..i + 3)
            .is_some_and(|s| s.iter().all(u8::is_ascii_hexdigit))
    }) {
        return false;
    }
    let Ok(parsed) = url::Url::parse(value) else {
        return false;
    };
    parsed.scheme() == "https"
        && parsed.port_or_known_default() == Some(443)
        && matches!(parsed.host(), Some(url::Host::Domain(host)) if host.contains('.') && host.bytes().all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.'|b'-')))
}

struct PageEnvelope {
    code: Option<i64>,
    title: String,
    markdown: Option<String>,
}
fn decode(body: &[u8]) -> Option<PageEnvelope> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = read(&wire, "code")?;
    let data: ProviderFields = read::<Option<ProviderFields>>(&wire, "data")?.unwrap_or_default();
    let metadata: ProviderFields =
        read::<Option<ProviderFields>>(&data, "metadata")?.unwrap_or_default();
    Some(PageEnvelope {
        code,
        title: read::<Option<String>>(&metadata, "title")?.unwrap_or_default(),
        markdown: read(&data, "markdown")?,
    })
}
fn read<T: serde::de::DeserializeOwned + Default>(
    fields: &ProviderFields,
    name: &str,
) -> Option<T> {
    match fields.0.get(name) {
        None => Some(T::default()),
        Some(raw) => serde_json::from_str(raw.get()).ok(),
    }
}
