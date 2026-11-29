// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend webhooks query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects one webhook.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetWebhookInput {
    /// The webhook ID.
    pub id: String,
}
/// Contains subscription metadata and excludes its signing secret.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct Webhook {
    /// The webhook ID.
    pub id: String,
    /// The HTTPS receiver URL.
    pub endpoint: String,
    /// Subscribed provider event types.
    pub events: Vec<String>,
    /// Enabled or disabled.
    pub status: String,
    /// The creation timestamp.
    pub created_at: String,
}
/// Cursor and limit for listWebhooks.
pub type ListWebhooksInput = crate::PageInput;
/// Contains one webhook page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct WebhookPage {
    /// Webhook metadata.
    pub data: Vec<Webhook>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects one delivery event.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetWebhookEventInput {
    /// The subscription ID.
    #[serde(rename = "webhookId")]
    pub webhook_id: String,
    /// The delivery event ID.
    #[serde(rename = "eventId")]
    pub event_id: String,
}
/// Contains delivery metadata without the payload.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct WebhookEvent {
    /// The event ID.
    pub id: String,
    /// The provider event type.
    pub r#type: String,
    /// The event timestamp.
    pub created_at: String,
    /// Pending, attempting, success, or failed.
    pub status: String,
    /// The next scheduled attempt timestamp, when present.
    pub next_attempt_at: String,
}
/// Selects one delivery event page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListWebhookEventsInput {
    /// The subscription ID.
    #[serde(rename = "webhookId")]
    pub webhook_id: String,
    /// The page size from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive event cursor.
    pub after: String,
}
/// Contains one delivery event page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct WebhookEventPage {
    /// Delivery event metadata.
    pub data: Vec<WebhookEvent>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects one delivery attempt page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListWebhookEventAttemptsInput {
    /// The subscription ID.
    #[serde(rename = "webhookId")]
    pub webhook_id: String,
    /// The delivery event ID.
    #[serde(rename = "eventId")]
    pub event_id: String,
    /// The page size from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive attempt cursor.
    pub after: String,
}
/// Contains delivery status without receiver response data.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct WebhookEventAttempt {
    /// The attempt ID.
    pub id: String,
    /// The receiver response status.
    pub http_status_code: i64,
    /// The delivery timestamp.
    pub sent_at: String,
}
/// Contains one delivery attempt page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct WebhookEventAttemptPage {
    /// Delivery status metadata.
    pub data: Vec<WebhookEventAttempt>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
pub(super) fn decode_webhook(fields: &ProviderFields) -> Option<Webhook> {
    Some(Webhook {
        id: fields.value_or_default("id")?,
        endpoint: fields.value_or_default("endpoint")?,
        events: fields
            .optional::<Vec<Option<String>>>("events")
            .ok()?
            .unwrap_or_default()
            .into_iter()
            .map(Option::unwrap_or_default)
            .collect(),
        status: fields.value_or_default("status")?,
        created_at: fields.value_or_default("created_at")?,
    })
}
fn decode_webhook_page(fields: &ProviderFields) -> Option<WebhookPage> {
    Some(WebhookPage {
        data: fields.records("data", true, decode_webhook)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
pub(super) fn decode_webhook_event(fields: &ProviderFields) -> Option<WebhookEvent> {
    Some(WebhookEvent {
        id: fields.value_or_default("id")?,
        r#type: fields.value_or_default("type")?,
        created_at: fields.value_or_default("created_at")?,
        status: fields.value_or_default("status")?,
        next_attempt_at: fields.value_or_default("next_attempt_at")?,
    })
}
fn decode_webhook_event_page(fields: &ProviderFields) -> Option<WebhookEventPage> {
    Some(WebhookEventPage {
        data: fields.records("data", true, decode_webhook_event)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
fn decode_webhook_event_attempt(fields: &ProviderFields) -> Option<WebhookEventAttempt> {
    Some(WebhookEventAttempt {
        id: fields.value_or_default("id")?,
        http_status_code: fields.integer("http_status_code")?,
        sent_at: fields.value_or_default("sent_at")?,
    })
}
fn decode_webhook_event_attempt_page(fields: &ProviderFields) -> Option<WebhookEventAttemptPage> {
    Some(WebhookEventAttemptPage {
        data: fields.records("data", true, decode_webhook_event_attempt)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Bound getWebhook query.
pub struct GetWebhookOperation(pub(crate) Arc<Client>);
impl Query for GetWebhookOperation {
    type Input = GetWebhookInput;
    type Output = Webhook;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetWebhook::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getWebhook",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/webhooks/{id}"),
            "found",
            |fields| {
                let value = decode_webhook(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getWebhook to its Resend connection and branch targets.
pub fn new_get_webhook_step<I>(
    config: QueryStepConfig<I, GetWebhookOperation>,
) -> Result<QueryStep<I, GetWebhookOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listWebhooks query.
pub struct ListWebhooksOperation(pub(crate) Arc<Client>);
impl Query for ListWebhooksOperation {
    type Input = ListWebhooksInput;
    type Output = WebhookPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListWebhooks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listWebhooks",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/webhooks{query}"),
            "listed",
            decode_webhook_page,
        )
    }
}
/// Bind listWebhooks to its Resend connection and branch targets.
pub fn new_list_webhooks_step<I>(
    config: QueryStepConfig<I, ListWebhooksOperation>,
) -> Result<QueryStep<I, ListWebhooksOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getWebhookEvent query.
pub struct GetWebhookEventOperation(pub(crate) Arc<Client>);
impl Query for GetWebhookEventOperation {
    type Input = GetWebhookEventInput;
    type Output = WebhookEvent;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetWebhookEvent::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.webhook_id.trim().is_empty() || input.event_id.trim().is_empty() {
            return failed(
                "getWebhookEvent",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let webhook_id = crate::queries::escape_component(&input.webhook_id, false);
        let event_id = crate::queries::escape_component(&input.event_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/webhooks/{webhook_id}/events/{event_id}"),
            "found",
            |fields| {
                let value = decode_webhook_event(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getWebhookEvent to its Resend connection and branch targets.
pub fn new_get_webhook_event_step<I>(
    config: QueryStepConfig<I, GetWebhookEventOperation>,
) -> Result<QueryStep<I, GetWebhookEventOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listWebhookEvents query.
pub struct ListWebhookEventsOperation(pub(crate) Arc<Client>);
impl Query for ListWebhookEventsOperation {
    type Input = ListWebhookEventsInput;
    type Output = WebhookEventPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListWebhookEvents::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.webhook_id.trim().is_empty() {
            return failed(
                "listWebhookEvents",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listWebhookEvents",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let webhook_id = crate::queries::escape_component(&input.webhook_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/webhooks/{webhook_id}/events{query}"),
            "listed",
            decode_webhook_event_page,
        )
    }
}
/// Bind listWebhookEvents to its Resend connection and branch targets.
pub fn new_list_webhook_events_step<I>(
    config: QueryStepConfig<I, ListWebhookEventsOperation>,
) -> Result<QueryStep<I, ListWebhookEventsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listWebhookEventAttempts query.
pub struct ListWebhookEventAttemptsOperation(pub(crate) Arc<Client>);
impl Query for ListWebhookEventAttemptsOperation {
    type Input = ListWebhookEventAttemptsInput;
    type Output = WebhookEventAttemptPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListWebhookEventAttempts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.webhook_id.trim().is_empty() || input.event_id.trim().is_empty() {
            return failed(
                "listWebhookEventAttempts",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listWebhookEventAttempts",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let webhook_id = crate::queries::escape_component(&input.webhook_id, false);
        let event_id = crate::queries::escape_component(&input.event_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/webhooks/{webhook_id}/events/{event_id}/attempts{query}"),
            "listed",
            decode_webhook_event_attempt_page,
        )
    }
}
/// Bind listWebhookEventAttempts to its Resend connection and branch targets.
pub fn new_list_webhook_event_attempts_step<I>(
    config: QueryStepConfig<I, ListWebhookEventAttemptsOperation>,
) -> Result<QueryStep<I, ListWebhookEventAttemptsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
