// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, ticket_status_response::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use ring::{
    digest,
    rand::{SecureRandom, SystemRandom},
};
use std::{
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Query the provider for the ticket status list.
pub struct ListTicketStatusesOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
}
impl ListTicketStatusesOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_signing_sources(client, SystemTime::now, || {
            let mut bytes = [0; 16];
            SystemRandom::new().fill(&mut bytes).ok()?;
            Some(bytes)
        })
    }
    /// Bind request-signing inputs, resolving a fresh timestamp and nonce on each attempt.
    pub fn with_signing_sources(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
        nonce: impl Fn() -> Option<[u8; 16]> + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
            nonce: Arc::new(nonce),
        }
    }

    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListTicketStatusesOutput>>> {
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
            _ => {}
        }
        if response.status() != 200 {
            let kind = match response.status() {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                "Udesk rejected the request",
            )));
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
impl Query for ListTicketStatusesOperation {
    type Input = ListTicketStatusesInput;
    type Output = ListTicketStatusesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTicketStatuses::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_email(credentials.admin_email.reveal())
                    && valid_credential(credentials.api_token.reveal()) =>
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
        let Some(nonce) = (self.nonce)() else {
            return retry(FailureKind::Availability, "Request nonce unavailable", 0.0);
        };
        let now = (self.clock)();
        let seconds = match now.duration_since(UNIX_EPOCH) {
            Ok(d) => i128::from(d.as_secs()),
            Err(e) => -(e.duration().as_nanos() as i128 + 999_999_999) / 1_000_000_000,
        };
        let timestamp = seconds.to_string();
        let nonce = hex(&nonce);
        let email = credentials.admin_email.reveal();
        let token = credentials.api_token.reveal();
        let material = format!("{email}&{token}&{timestamp}&{nonce}&v2");
        let signature = hex(digest::digest(&digest::SHA256, material.as_bytes()).as_ref());
        let mut params = form_urlencoded::Serializer::new(String::new());
        params.append_pair("email", email);
        if let Some(enabled) = input.enabled_only {
            params.append_pair("enable", if enabled { "true" } else { "false" });
        }
        params
            .append_pair("nonce", &nonce)
            .append_pair("sign", &signature)
            .append_pair("sign_version", "v2")
            .append_pair("timestamp", &timestamp);
        let query = params.finish().replace('*', "%2A").replace("%7E", "~");
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}/open_api_v1/tickets/status?{query}", self.client.origin),
        )
        .header("Accept", "application/json");
        match self.fetch(request) {
            Ok(body) => decode_statuses(&body),
            Err(outcome) => *outcome,
        }
    }
}
fn valid_email(value: &str) -> bool {
    let Some((user, host)) = value.split_once('@') else {
        return false;
    };
    value.len() <= 320
        && value.trim() == value
        && !user.is_empty()
        && host.contains('.')
        && !host.contains('@')
        && !value.contains([' ', '\r', '\n', '\t', '&', '=', '?', '#'])
}
fn valid_credential(text: &str) -> bool {
    !text.is_empty() && text.len() <= 512 && text.bytes().all(|b| (33..127).contains(&b))
}
fn hex(bytes: &[u8]) -> String {
    use std::fmt::Write;
    let mut output = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        write!(output, "{byte:02x}").expect("String formatting cannot fail");
    }
    output
}
fn decode_statuses(body: &[u8]) -> QueryAttempt<ListTicketStatusesOutput> {
    let Some(reply) = decode::<StatusEnvelope>(body) else {
        return invalid();
    };
    match reply.code {
        Some(1000) => {}
        None => return invalid(),
        Some(code) => {
            return failed(
                "providerRejected",
                if code == 2059 {
                    FailureKind::Authentication
                } else {
                    FailureKind::ProviderRejection
                },
                "Udesk rejected the request",
            );
        }
    }
    let Some(entries) = reply.statuses else {
        return invalid();
    };
    let mut statuses = Vec::with_capacity(entries.len());
    for entry in entries {
        let (Some(status_id), Some(enabled)) = (entry.status_id, entry.enabled) else {
            return invalid();
        };
        if status_id <= 0 || entry.name.is_empty() || entry.english_name.is_empty() {
            return invalid();
        }
        statuses.push(TicketStatus {
            status_id,
            name: entry.name,
            english_name: entry.english_name,
            enabled,
            color: entry.color,
        });
    }
    QueryAttempt::branch(
        "listed",
        ListTicketStatusesOutput { statuses },
        Receipt::default(),
        None,
    )
}
fn invalid() -> QueryAttempt<ListTicketStatusesOutput> {
    failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Udesk status response",
    )
}
/// Bind the ticket status list query to its manifest retry defaults and application branches.
pub fn new_list_ticket_statuses_step<I>(
    config: QueryStepConfig<I, ListTicketStatusesOperation>,
) -> Result<QueryStep<I, ListTicketStatusesOperation>, ValidationError> {
    if config.connection.provider != "udesk" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<ListTicketStatusesOutput> {
    QueryAttempt::branch(
        branch,
        ListTicketStatusesOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "udesk", "listTicketStatuses", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListTicketStatusesOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "udesk", "listTicketStatuses", message),
        delay,
    )
}
