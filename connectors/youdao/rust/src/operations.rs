// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// Translate a bounded string through Youdao using call-time credentials.
pub struct TranslateTextOperation {
    client: Arc<Client>,
    signing_source: Box<dyn Fn() -> std::io::Result<([u8; 16], i64)> + Send + Sync>,
}
impl TranslateTextOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_signing_source(client, || {
            let mut salt = [0; 16];
            getrandom::fill(&mut salt).map_err(std::io::Error::other)?;
            let timestamp = SystemTime::now()
                .duration_since(SystemTime::UNIX_EPOCH)
                .map_err(std::io::Error::other)?
                .as_secs() as i64;
            Ok((salt, timestamp))
        })
    }
    /// Construct a query with an injected salt and Unix timestamp source. Called once per signed request.
    pub fn with_signing_source(
        client: Arc<Client>,
        source: impl Fn() -> std::io::Result<([u8; 16], i64)> + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            signing_source: Box::new(source),
        }
    }
}

impl Query for TranslateTextOperation {
    type Input = TranslateTextInput;
    type Output = TextTranslation;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::TranslateText::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let client = &self.client;
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                TextTranslation::default(),
                Receipt::default(),
                Some(Failure::new(kind, "youdao", "translateText", message)),
            )
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(
                Failure::new(
                    kind,
                    "youdao",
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
            || input.text.chars().count() > 5000
            || !valid_language(&input.source_language)
            || !valid_language(&input.target_language)
            || input.target_language == "auto"
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid text or language selection",
            );
        }
        let credentials = match client.credentials.resolve(call) {
            Ok(material)
                if valid_key(&material.app_key) && !material.app_secret.reveal().is_empty() =>
            {
                material
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Translation credentials unavailable",
                );
            }
        };
        let (salt, time) = match (self.signing_source)() {
            Ok(v) => v,
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        let salt = hex::encode(salt);
        let time = time.to_string();
        let sign = signature(
            &credentials.app_key,
            &input.text,
            &salt,
            &time,
            credentials.app_secret.reveal(),
        );
        let fields = [
            ("q", input.text.as_str()),
            ("from", &input.source_language),
            ("to", &input.target_language),
            ("appKey", &credentials.app_key),
            ("curtime", &time),
            ("salt", &salt),
            ("signType", "v3"),
            ("sign", &sign),
        ];
        let form = fields
            .into_iter()
            .map(|(k, v)| (k.to_owned(), vec![v.to_owned()]))
            .collect::<BTreeMap<_, _>>();
        let request =
            providerhttp::ProviderHttpRequest::new("POST", format!("{}/api", client.endpoint))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Accept", "application/json")
                .body(providerhttp::encode_query_values(&form).into_bytes());
        let mut response = match client.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, 0.0),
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
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Provider rejected translation",
            );
        }
        let row: ProviderFields = match serde_json::from_slice(&bytes) {
            Ok(row) => row,
            Err(_) => return malformed(),
        };
        let Some(code) = field::<String>(&row, "errorcode") else {
            return malformed();
        };
        let Some(translations) = field::<Vec<Option<String>>>(&row, "translation") else {
            return malformed();
        };
        match code.as_str() {
            "0" => {
                let values: Vec<_> = translations
                    .into_iter()
                    .map(Option::unwrap_or_default)
                    .collect();
                if values.is_empty()
                    || values.len() > 10
                    || values.iter().any(|v| v.is_empty() || v.len() > 65536)
                {
                    return malformed();
                }
                QueryAttempt::branch(
                    "translated",
                    TextTranslation {
                        translation: values,
                        source_language: input.source_language.clone(),
                        target_language: input.target_language.clone(),
                    },
                    Receipt::default(),
                    None,
                )
            }
            "" => malformed(),
            "411" | "412" => retry(FailureKind::RateLimit, delay),
            "302" | "303" | "304" => retry(FailureKind::Availability, delay),
            "108" | "111" | "202" | "203" | "206" | "401" => failed(
                "providerRejected",
                FailureKind::Authentication,
                "Youdao rejected credentials or account",
            ),
            _ => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Youdao rejected translation",
            ),
        }
    }
}

/// Bind a translated branch and optional business outcomes to the Youdao connection.
pub fn new_translate_text_step<I>(
    config: QueryStepConfig<I, TranslateTextOperation>,
) -> Result<QueryStep<I, TranslateTextOperation>, ValidationError> {
    if config.connection.provider != "youdao" {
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
    !code.is_empty()
        && code.len() <= 24
        && code.bytes().all(|b| b.is_ascii_alphabetic() || b == b'-')
}
fn valid_key(key: &str) -> bool {
    (1..=256).contains(&key.len()) && key.bytes().all(|b| (0x21..=0x7e).contains(&b))
}
fn signature(key: &str, text: &str, salt: &str, time: &str, secret: &str) -> String {
    let mut digest = Sha256::new();
    digest.update(key);
    let size = text.chars().count();
    if size > 20 {
        let prefix = text.char_indices().nth(10).unwrap().0;
        let suffix = text.char_indices().nth(size - 10).unwrap().0;
        digest.update(&text[..prefix]);
        digest.update(size.to_string());
        digest.update(&text[suffix..]);
    } else {
        digest.update(text);
    }
    digest.update(salt);
    digest.update(time);
    digest.update(secret);
    hex::encode(digest.finalize())
}
