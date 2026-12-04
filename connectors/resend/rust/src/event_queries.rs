// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects an event type by ID or name.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetEventInput {
    /// Identifier is the event ID or name.
    pub identifier: String,
}
/// Selects one event type page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListEventsInput {
    /// Limit is the page size from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// After is the exclusive event cursor.
    pub after: String,
}
/// Contains an automation event type and its schema.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct Event {
    /// ID is the event ID.
    pub id: String,
    /// Name is the event name.
    pub name: String,
    /// Schema maps payload keys to supported types.
    pub schema: std::collections::BTreeMap<String, String>,
    /// CreatedAt is the creation timestamp.
    pub created_at: String,
    /// UpdatedAt is the optional update timestamp.
    pub updated_at: String,
}
pub(super) fn decode_event(fields: &ProviderFields) -> Option<Event> {
    Some(Event {
        id: fields.value_or_default("id")?,
        name: fields.value_or_default("name")?,
        schema: event_schema(fields)?,
        created_at: fields.value_or_default("created_at")?,
        updated_at: fields.value_or_default("updated_at")?,
    })
}
/// Contains one event type page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EventPage {
    /// Data contains event type summaries.
    pub data: Vec<Event>,
    /// HasMore reports whether another page exists.
    pub has_more: bool,
}
fn decode_event_page(fields: &ProviderFields) -> Option<EventPage> {
    Some(EventPage {
        data: fields
            .optional::<Vec<Option<ProviderFields>>>("data")
            .ok()??
            .into_iter()
            .map(|row| decode_event(&row.unwrap_or_default()))
            .collect::<Option<_>>()?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// The getEvent query bound to a Resend connection.
pub struct GetEventOperation(pub(crate) Arc<Client>);
impl Query for GetEventOperation {
    type Input = GetEventInput;
    type Output = Event;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEvent::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "getEvent",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let value = decode_event(fields)?;
                (!value.id.is_empty()).then_some(value)
            })
    }
}
/// Bind getEvent to a named Resend connection and branch targets.
pub fn new_get_event_step<I>(
    config: QueryStepConfig<I, GetEventOperation>,
) -> Result<QueryStep<I, GetEventOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The listEvents query bound to a Resend connection.
pub struct ListEventsOperation(pub(crate) Arc<Client>);
impl Query for ListEventsOperation {
    type Input = ListEventsInput;
    type Output = EventPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListEvents::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "listEvents",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0
            .read(call, &self.definition(), &path, "listed", decode_event_page)
    }
}
/// Bind listEvents to a named Resend connection and branch targets.
pub fn new_list_events_step<I>(
    config: QueryStepConfig<I, ListEventsOperation>,
) -> Result<QueryStep<I, ListEventsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

impl GetEventInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/events/{}",
            crate::resource_query_parameters::segment(&self.identifier)?
        ))
    }
}

impl ListEventsInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/events{}",
            crate::queries::resource_page_query(self.limit, &self.after, false)?
        ))
    }
}

fn event_schema(fields: &ProviderFields) -> Option<std::collections::BTreeMap<String, String>> {
    let entries =
        fields.value_or_default::<std::collections::BTreeMap<String, Option<String>>>("schema")?;
    Some(
        entries
            .into_iter()
            .map(|(key, value)| (key, value.unwrap_or_default()))
            .collect(),
    )
}
