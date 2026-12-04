// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::MeiqiaFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the approved metadata for one Meiqia conversation.
pub struct GetConversationOperation(pub(crate) Arc<Client>);

impl Query for GetConversationOperation {
    type Input = GetConversationInput;
    type Output = GetConversationOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetConversation::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let id = input.conversation_id;
        if id <= 0 {
            return failed(
                "defect",
                FailureKind::Validation,
                "Meiqia requires a positive conversation ID",
            );
        }
        let credentials = match self.0.credentials.resolve(call) {
            Ok(credentials) if valid_credential(credentials.reveal(), 1024) => credentials,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Meiqia Access Token is unavailable or invalid",
                );
            }
        };
        let url = format!("https://api.meiqia.com/v1/conversations/{id}");
        let authorization = format!("Bearer {}", credentials.reveal());
        let request = providerhttp::ProviderHttpRequest::new("GET", url)
            .header("Accept", "application/json")
            .header("Authorization", authorization);
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Meiqia conversation request failed",
                    0.0,
                );
            }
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
                        "Meiqia rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "Meiqia conversation service is temporarily unavailable",
                        delay,
                    )
                };
            }
            404 => {
                return failed(
                    "noData",
                    FailureKind::NotFound,
                    "Meiqia did not find the conversation",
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
                    &format!("Meiqia rejected conversation request with HTTP {status}"),
                );
            }
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Meiqia response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Meiqia response was interrupted",
                    0.0,
                );
            }
        };
        match decode_conversation(&body, id) {
            Some(value)
                if [
                    value.started_at.as_str(),
                    value.ended_at.as_str(),
                    value.main_channel.as_str(),
                ]
                .iter()
                .any(|field| field.contains(credentials.reveal())) =>
            {
                failed(
                    "defect",
                    FailureKind::Authentication,
                    "Meiqia returned connection credentials in metadata",
                )
            }
            Some(value) => QueryAttempt::branch("found", value, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Meiqia returned invalid conversation data",
            ),
        }
    }
}
/// Bind the conversation query to its manifest retry defaults and application branches.
pub fn new_get_conversation_step<I>(
    config: QueryStepConfig<I, GetConversationOperation>,
) -> Result<QueryStep<I, GetConversationOperation>, ValidationError> {
    if config.connection.provider != "meiqia" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_conversation(body: &[u8], id: i64) -> Option<GetConversationOutput> {
    let fields: MeiqiaFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    if fields.optional::<i64>("conv_id").ok()?? != id {
        return None;
    }
    let started_at: String = fields.optional("conv_start_tm").ok()?.unwrap_or_default();
    let ended_at: String = fields.optional("conv_end_tm").ok()?.unwrap_or_default();
    let main_channel: String = fields.optional("main_channel").ok()?.unwrap_or_default();
    if started_at.is_empty()
        || started_at.len() > 64
        || ended_at.len() > 64
        || main_channel.len() > 64
    {
        return None;
    }
    Some(GetConversationOutput {
        conversation_id: id,
        started_at,
        ended_at,
        main_channel,
    })
}

fn valid_credential(value: &str, limit: usize) -> bool {
    !value.is_empty()
        && value.len() <= limit
        && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetConversationOutput> {
    QueryAttempt::branch(
        branch,
        GetConversationOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "meiqia", "getConversation", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetConversationOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "meiqia", "getConversation", message),
        delay,
    )
}
