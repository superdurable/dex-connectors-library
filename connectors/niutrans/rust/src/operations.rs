// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// Translate a bounded string through NiuTrans using call-time credentials.
pub struct TranslateTextOperation(pub(crate) Arc<Client>);

impl Query for TranslateTextOperation {
    type Input = TranslateTextInput;
    type Output = TranslateTextOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::TranslateText::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let client = &self.0;
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                TranslateTextOutput::default(),
                Receipt::default(),
                Some(Failure::new(kind, "niutrans", "translateText", message)),
            )
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(
                Failure::new(
                    kind,
                    "niutrans",
                    "translateText",
                    "Translation request must be retried",
                ),
                delay,
            )
        };
        let malformed = || {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Provider returned invalid translation data",
            )
        };
        if input.text.trim().is_empty()
            || input.text.chars().count() > 1000
            || !valid_language(&input.from)
            || !valid_language(&input.to)
            || input.from == input.to
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid text or language selection",
            );
        }
        let credentials = match client.credentials.resolve(call) {
            Ok(material) if valid_key(material.reveal()) => material,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Translation credentials unavailable",
                );
            }
        };
        let fields = [
            ("apikey", credentials.reveal()),
            ("from", &input.from),
            ("to", &input.to),
            ("src_text", &input.text),
        ];
        let form = fields
            .into_iter()
            .map(|(k, v)| (k.to_owned(), vec![v.to_owned()]))
            .collect::<BTreeMap<_, _>>();
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/NiuTransServer/translation", client.endpoint),
        )
        .header("Content-Type", "application/x-www-form-urlencoded")
        .header("Accept", "application/json")
        .body(providerhttp::encode_query_values(&form).into_bytes());
        let mut response = match client.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, 0.0),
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
        let bytes = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes)
        {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Translation response exceeded the configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    401 | 403 => FailureKind::Authentication,
                    400 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
                "Provider rejected translation",
            );
        }
        let row: ProviderFields = match serde_json::from_str(&String::from_utf8_lossy(&bytes)) {
            Ok(row) => row,
            Err(_) => return malformed(),
        };
        let Some(code) = field::<String>(&row, "error_code") else {
            return malformed();
        };
        let Some(translated_text) = field::<String>(&row, "tgt_text") else {
            return malformed();
        };
        match code.as_str() {
            "10001" => retry(FailureKind::RateLimit, 0.0),
            "13008" => retry(FailureKind::Availability, 0.0),
            "" if translated_text.is_empty()
                || translated_text.len() > client.max_response_bytes =>
            {
                malformed()
            }
            "" => QueryAttempt::branch(
                "translated",
                TranslateTextOutput { translated_text },
                Receipt::default(),
                None,
            ),
            _ => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "NiuTrans rejected translation",
            ),
        }
    }
}

/// Bind a translated branch and optional business outcomes to the NiuTrans connection.
pub fn new_translate_text_step<I>(
    config: QueryStepConfig<I, TranslateTextOperation>,
) -> Result<QueryStep<I, TranslateTextOperation>, ValidationError> {
    if config.connection.provider != "niutrans" {
        return Err(ValidationError::new("Translation provider differs"));
    }
    QueryStep::new(config)
}
fn field<T: serde::de::DeserializeOwned + Default>(row: &ProviderFields, name: &str) -> Option<T> {
    match row.0.get(name) {
        Some(raw) => serde_json::from_str::<Option<T>>(raw.get())
            .ok()
            .map(Option::unwrap_or_default),
        None => Some(T::default()),
    }
}
fn valid_language(code: &str) -> bool {
    (2..=12).contains(&code.len())
        && code.as_bytes()[0].is_ascii_alphabetic()
        && code.bytes().all(|b| b.is_ascii_alphabetic() || b == b'-')
}
fn valid_key(key: &str) -> bool {
    (1..=512).contains(&key.len()) && key.bytes().all(|b| (0x21..=0x7e).contains(&b))
}
