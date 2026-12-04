// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, video_page::decode_video_page};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Query the provider for the authorized video metadata.
pub struct ListUserVideosOperation {
    client: Arc<Client>,
}
impl ListUserVideosOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self { client }
    }
    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<UserVideosPage>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Transport,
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
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes)
            .map_err(|error| {
            Box::new(match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                ),
                _ => retry(FailureKind::Transport, "Response interrupted", 0.0),
            })
        })?;
        if response.status() != 200 {
            return Err(Box::new(failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Kuaishou rejected the request",
            )));
        }
        Ok(body)
    }
}
impl Query for ListUserVideosOperation {
    type Input = ListUserVideosInput;
    type Output = UserVideosPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListUserVideos::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !input.cursor.is_empty() && !opaque(&input.cursor, 128) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Kuaishou cursor is invalid",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if opaque(&credentials.app_id, 4096)
                    && opaque(credentials.access_token.reveal(), 4096) =>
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
        let mut url = format!(
            "{}/openapi/photo/list?access_token={}&app_id={}&count={}",
            self.client.base_url,
            encode(credentials.access_token.reveal()),
            encode(&credentials.app_id),
            self.client.page_size
        );
        if !input.cursor.is_empty() {
            url.push_str("&cursor=");
            url.push_str(&encode(&input.cursor));
        }
        let request =
            providerhttp::ProviderHttpRequest::new("GET", url).header("Accept", "application/json");
        match self.fetch(request) {
            Ok(body) => match decode_video_page(&body, self.client.page_size) {
                Ok(Some(output)) => {
                    QueryAttempt::branch("listed", output, Receipt::default(), None)
                }
                Ok(None) => failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Kuaishou rejected the video request",
                ),
                Err(()) => failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid Kuaishou video response",
                ),
            },
            Err(attempt) => *attempt,
        }
    }
}
pub(super) fn opaque(text: &str, limit: usize) -> bool {
    !text.is_empty() && text.len() <= limit && text.bytes().all(|byte| (33..=126).contains(&byte))
}

fn encode(text: &str) -> String {
    use std::fmt::Write;
    let mut encoded = String::new();
    for byte in text.bytes() {
        if byte.is_ascii_alphanumeric() || b"-._~".contains(&byte) {
            encoded.push(char::from(byte));
        } else {
            write!(encoded, "%{byte:02X}").expect("writing to a String cannot fail");
        }
    }
    encoded
}

/// Bind the authorized video metadata query to its manifest retry defaults and application branches.
pub fn new_list_user_videos_step<I>(
    config: QueryStepConfig<I, ListUserVideosOperation>,
) -> Result<QueryStep<I, ListUserVideosOperation>, ValidationError> {
    if config.connection.provider != "kuaishou" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<UserVideosPage> {
    QueryAttempt::branch(
        branch,
        UserVideosPage::default(),
        Receipt::default(),
        Some(Failure::new(kind, "kuaishou", "listUserVideos", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<UserVideosPage> {
    QueryAttempt::retry(
        Failure::new(kind, "kuaishou", "listUserVideos", message),
        delay,
    )
}
