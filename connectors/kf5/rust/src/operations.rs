// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::KF5Fields};
use base64::Engine;
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the approved metadata for one KF5 ticket.
pub struct GetTicketOperation(pub(crate) Arc<Client>);

impl Query for GetTicketOperation {
    type Input = GetTicketInput;
    type Output = GetTicketOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTicket::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let id = input.ticket_id;
        if id <= 0 {
            return failed(
                "defect",
                FailureKind::Validation,
                "KF5 requires a positive ticket ID",
            );
        }
        let credentials = match self.0.credentials.resolve(call) {
            Ok(credentials)
                if valid_tenant(&credentials.subdomain)
                    && valid_credential(credentials.email.reveal(), 254)
                    && credentials.email.reveal().matches('@').count() == 1
                    && valid_credential(credentials.api_token.reveal(), 1024) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "KF5 tenant credentials are unavailable or invalid",
                );
            }
        };
        let url = format!(
            "https://{}.kf5.com/apiv2/tickets/{id}.json",
            credentials.subdomain
        );
        let encoded = base64::engine::general_purpose::STANDARD.encode(format!(
            "{}/token:{}",
            credentials.email.reveal(),
            credentials.api_token.reveal()
        ));
        let authorization = format!("Basic {encoded}");
        let request = providerhttp::ProviderHttpRequest::new("GET", url)
            .header("Accept", "application/json")
            .header("Authorization", authorization);
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => return retry(FailureKind::Availability, "KF5 ticket request failed", 0.0),
        };
        let status = response.status();
        match status {
            408 | 429 | 500.. => {
                let delay = providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                );
                return if status == 429 {
                    retry(
                        FailureKind::RateLimit,
                        "KF5 rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "KF5 ticket service is temporarily unavailable",
                        delay,
                    )
                };
            }
            404 => {
                return failed(
                    "noData",
                    FailureKind::NotFound,
                    "KF5 did not find the ticket",
                );
            }
            200 => {}
            _ => {
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return failed(
                    "providerRejected",
                    kind,
                    &format!("KF5 rejected ticket request with HTTP {status}"),
                );
            }
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "KF5 response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "KF5 response was interrupted",
                    0.0,
                );
            }
        };
        match decode_ticket(&body, id) {
            Some(value)
                if [
                    value.status.as_str(),
                    value.priority.as_str(),
                    value.r#type.as_str(),
                    value.created_at.as_str(),
                    value.updated_at.as_str(),
                ]
                .iter()
                .any(|field| {
                    [credentials.email.reveal(), credentials.api_token.reveal()]
                        .iter()
                        .any(|secret| field.contains(secret))
                }) =>
            {
                failed(
                    "defect",
                    FailureKind::Authentication,
                    "KF5 returned connection credentials in metadata",
                )
            }
            Some(value) => QueryAttempt::branch("found", value, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "KF5 returned invalid ticket data",
            ),
        }
    }
}
/// Bind the ticket query to its manifest retry defaults and application branches.
pub fn new_get_ticket_step<I>(
    config: QueryStepConfig<I, GetTicketOperation>,
) -> Result<QueryStep<I, GetTicketOperation>, ValidationError> {
    if config.connection.provider != "kf5" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_ticket(body: &[u8], id: i64) -> Option<GetTicketOutput> {
    let fields: KF5Fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let fields: KF5Fields = fields.optional("ticket").ok()??;
    if fields.optional::<i64>("id").ok()?? != id {
        return None;
    }
    let status: String = fields.optional("status").ok()?.unwrap_or_default();
    let priority: String = fields.optional("priority").ok()?.unwrap_or_default();
    let r#type: String = fields.optional("type").ok()?.unwrap_or_default();
    let created_at: String = fields.optional("created_at").ok()?.unwrap_or_default();
    let updated_at: String = fields.optional("updated_at").ok()?.unwrap_or_default();
    if !matches!(
        status.as_str(),
        "new" | "open" | "pending" | "solved" | "closed"
    ) || priority.len() > 30
        || r#type.len() > 30
        || created_at.len() > 40
        || updated_at.len() > 40
    {
        return None;
    }
    Some(GetTicketOutput {
        ticket_id: id,
        status,
        priority,
        r#type,
        created_at,
        updated_at,
    })
}

fn valid_credential(value: &str, limit: usize) -> bool {
    !value.is_empty()
        && value.len() <= limit
        && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn valid_tenant(value: &str) -> bool {
    (1..=63).contains(&value.len())
        && !value.starts_with('-')
        && !value.ends_with('-')
        && value
            .bytes()
            .all(|byte| byte.is_ascii_lowercase() || byte.is_ascii_digit() || byte == b'-')
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetTicketOutput> {
    QueryAttempt::branch(
        branch,
        GetTicketOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "kf5", "getTicket", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetTicketOutput> {
    QueryAttempt::retry(Failure::new(kind, "kf5", "getTicket", message), delay)
}
