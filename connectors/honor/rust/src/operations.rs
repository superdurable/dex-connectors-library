// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Query the provider for the owned app ID.
pub struct LookupAppIDOperation {
    client: Arc<Client>,
}
impl LookupAppIDOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self { client }
    }

    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<LookupAppIDOutput>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            200 => {}
            429 => {
                return Err(Box::new(retry(
                    FailureKind::RateLimit,
                    "Provider rate limit",
                    delay,
                )));
            }
            408 | 500.. => {
                return Err(Box::new(retry(
                    FailureKind::Availability,
                    "Provider unavailable",
                    delay,
                )));
            }
            status => {
                return Err(Box::new(failed(
                    "providerRejected",
                    match status {
                        401 => FailureKind::Authentication,
                        403 => FailureKind::Authorization,
                        _ => FailureKind::ProviderRejection,
                    },
                    "Provider rejected the request",
                )));
            }
        }
        let body = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes)
            .map_err(|error| {
            Box::new(match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                ),
                _ => retry(FailureKind::Availability, "Response interrupted", 0.0),
            })
        })?;
        Ok(body)
    }
}
impl Query for LookupAppIDOperation {
    type Input = LookupAppIDInput;
    type Output = LookupAppIDOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::LookupAppID::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_package(&input.package_name) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid Android package name",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(credentials.client_id.reveal())
                    && valid_credential(credentials.client_secret.reveal()) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid connection credentials",
                );
            }
        };
        let form = form_urlencoded::Serializer::new(String::new())
            .append_pair("client_id", credentials.client_id.reveal())
            .append_pair("client_secret", credentials.client_secret.reveal())
            .append_pair("grant_type", "client_credentials")
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let token_request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://iam.developer.honor.com/auth/token",
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/x-www-form-urlencoded")
        .body(form.into_bytes());
        let token_body = match self.fetch(token_request) {
            Ok(body) => body,
            Err(outcome) => return *outcome,
        };
        let Some(token) = decode_token(&token_body) else {
            return invalid();
        };
        const LOOKUP_ENDPOINT: &str =
            "https://appmarket-openapi-drcn.cloud.honor.com/openapi/v1/publish/get-app-id";
        let endpoint = format!("{LOOKUP_ENDPOINT}?pkgName={}", input.package_name);
        let lookup = providerhttp::ProviderHttpRequest::new("GET", endpoint)
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {token}"));
        match self.fetch(lookup) {
            Ok(body) => decode_app(&body, &input.package_name).unwrap_or_else(invalid),
            Err(outcome) => *outcome,
        }
    }
}
fn valid_credential(text: &str) -> bool {
    !text.is_empty() && text.len() <= 1024 && text.bytes().all(|b| (33..127).contains(&b))
}

fn field<T: serde::de::DeserializeOwned>(
    object: &ProviderFields,
    name: &str,
) -> Result<Option<T>, serde_json::Error> {
    match object.0.get(name) {
        None => Ok(None),
        Some(raw) => serde_json::from_str(raw.get()),
    }
}
fn decode_token(body: &[u8]) -> Option<String> {
    let token: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let value: String = field(&token, "access_token").ok()??;
    let kind: String = field(&token, "token_type").ok()??;
    let expires: i64 = field(&token, "expires_in").ok()??;
    (valid_credential(&value) && kind == "Bearer" && expires > 0).then_some(value)
}
fn invalid() -> QueryAttempt<LookupAppIDOutput> {
    failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid provider response",
    )
}
fn valid_package(name: &str) -> bool {
    name.len() <= 255
        && name.contains('.')
        && name.split('.').all(|part| {
            part.as_bytes().first().is_some_and(u8::is_ascii_alphabetic)
                && part.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
        })
}
fn decode_app(body: &[u8], package: &str) -> Option<QueryAttempt<LookupAppIDOutput>> {
    let envelope: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code: i64 = field(&envelope, "code").ok()??;
    let rows: Vec<Option<ProviderFields>> = field(&envelope, "data").ok()?.unwrap_or_default();
    let apps = rows
        .into_iter()
        .map(|row| {
            let fields = row.unwrap_or_default();
            Some(LookupAppIDOutput {
                app_id: field(&fields, "appid").ok()?.unwrap_or_default(),
                package_name: field(&fields, "packagename").ok()?.unwrap_or_default(),
            })
        })
        .collect::<Option<Vec<_>>>()?;
    if code != 0 {
        return Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "HONOR rejected the app query",
        ));
    }
    if apps.is_empty() {
        return Some(QueryAttempt::branch(
            "notFound",
            LookupAppIDOutput {
                package_name: package.into(),
                app_id: 0,
            },
            Receipt::default(),
            None,
        ));
    }
    let [app]: [LookupAppIDOutput; 1] = apps.try_into().ok()?;
    if app.package_name != package || app.app_id <= 0 {
        return None;
    }
    Some(QueryAttempt::branch("found", app, Receipt::default(), None))
}
/// Bind the owned app ID query to its manifest retry defaults and application branches.
pub fn new_lookup_app_id_step<I>(
    config: QueryStepConfig<I, LookupAppIDOperation>,
) -> Result<QueryStep<I, LookupAppIDOperation>, ValidationError> {
    if config.connection.provider != "honor" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<LookupAppIDOutput> {
    QueryAttempt::branch(
        branch,
        LookupAppIDOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "honor", "lookupAppID", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<LookupAppIDOutput> {
    QueryAttempt::retry(Failure::new(kind, "honor", "lookupAppID", message), delay)
}
