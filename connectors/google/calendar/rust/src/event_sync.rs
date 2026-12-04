// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Event, EventChangedTrigger,
    queries::calendar_path,
    responses::{WireEvent, convert_event},
};
use dex_connectors_sdk::{
    Call, ConnectionRef, Rfc3339NanoTimestamp, ValidationError,
    go_json::to_go_json_string,
    pollingtrigger::new_trigger_credential_call,
    providerhttp::parse_retry_after,
    trigger::{TriggerContext, TriggerDeliveryAbortedError, TriggerEvent},
};
use ring::digest::{SHA256, digest};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashSet,
    fmt::Write,
    sync::Arc,
    time::{Duration, SystemTime},
};

const PAGE_SIZE: &str = "250";
const MAX_BASELINE_PAGES: usize = 4000;
const MAX_CHANGES_PER_PAGE: usize = 500;

/// Calendar selected by the saved eventChanged binding.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EventChangedTriggerConfiguration {
    /// Calendar ID selected in Dex Web. Blank watches the authorized account's primary calendar.
    pub calendar_id: String,
    /// Display name stored by the picker.
    pub calendar_name: String,
}

impl EventChangedTriggerConfiguration {
    /// Reject leading or trailing whitespace in a calendar ID.
    pub fn validate(&self) -> Result<(), ValidationError> {
        if self.calendar_id.trim() != self.calendar_id {
            return Err(ValidationError::new(
                "eventChanged calendarId must not have surrounding whitespace",
            ));
        }
        Ok(())
    }

    /// Return the watched calendar ID, defaulting to the authorized account's primary calendar.
    pub fn watched_calendar_id(&self) -> &str {
        if self.calendar_id.is_empty() {
            "primary"
        } else {
            &self.calendar_id
        }
    }
}

/// Kind of change inferred from the provider status and timestamps.
#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub enum EventChangeKind {
    /// The update timestamp is within one second of creation.
    Created,
    /// A non-cancelled change outside the creation window.
    Updated,
    /// Google cancelled the event or a recurring instance.
    Cancelled,
}

/// A Calendar event version observed in an incremental sync page.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct EventChangedEvent {
    /// Calendar watched by the binding.
    pub calendar_id: String,
    /// Change kind derived from the provider resource.
    pub change_kind: EventChangeKind,
    /// Provider event snapshot. A cancelled event may have only its ID and status.
    pub event: Event,
}

#[derive(Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
struct SyncCursor {
    calendar_id: String,
    sync_token: String,
    #[serde(skip_serializing_if = "String::is_empty")]
    page_token: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct SyncPage {
    next_page_token: Option<String>,
    next_sync_token: Option<String>,
    items: Option<Vec<WireEvent>>,
}

#[derive(Debug)]
pub(crate) enum SyncError {
    InvalidCursor,
    RateLimited(Duration),
    Cancelled(TriggerDeliveryAbortedError),
    Unavailable,
    Malformed,
}

pub(crate) struct ChangePage {
    pub(crate) token: String,
    pub(crate) events: Vec<TriggerEvent<EventChangedEvent>>,
    pub(crate) has_more_pages: bool,
}

pub(crate) struct EventSync {
    pub(crate) client: Arc<Client>,
    call: Call<'static>,
    calendar_id: String,
}

impl EventSync {
    pub(crate) fn new(
        client: Arc<Client>,
        connection: &ConnectionRef,
        configuration: EventChangedTriggerConfiguration,
    ) -> Result<Self, ValidationError> {
        configuration.validate()?;
        Ok(Self {
            client,
            call: new_trigger_credential_call(
                connection,
                &EventChangedTrigger::definition().trigger,
            )?,
            calendar_id: configuration.watched_calendar_id().into(),
        })
    }

    pub(crate) fn seed(&self, context: &TriggerContext) -> Result<ChangePage, SyncError> {
        let mut page_token = String::new();
        let mut requested = HashSet::new();
        for _ in 0..MAX_BASELINE_PAGES {
            let result = self.list(context, "", &page_token)?;
            if let Some(sync_token) = result.next_sync_token.filter(|token| !token.is_empty()) {
                return self.page(sync_token, String::new(), Vec::new());
            }
            let Some(next) = result
                .next_page_token
                .filter(|token| !token.is_empty() && requested.insert(token.clone()))
            else {
                return Err(SyncError::Malformed);
            };
            page_token = next;
        }
        Err(SyncError::Malformed)
    }

    pub(crate) fn fetch(
        &self,
        context: &TriggerContext,
        position: &str,
    ) -> Result<ChangePage, SyncError> {
        let cursor: SyncCursor =
            serde_json::from_str(position).map_err(|_| SyncError::InvalidCursor)?;
        if cursor.sync_token.is_empty() || cursor.calendar_id != self.calendar_id {
            return Err(SyncError::InvalidCursor);
        }
        let result = self.list(context, &cursor.sync_token, &cursor.page_token)?;
        let items = result.items.unwrap_or_default();
        if items.len() > MAX_CHANGES_PER_PAGE {
            return Err(SyncError::Malformed);
        }
        let events = items
            .into_iter()
            .map(|item| {
                let event = convert_event(item, &self.calendar_id).ok_or(SyncError::Malformed)?;
                Ok(change_event(&self.calendar_id, event))
            })
            .collect::<Result<Vec<_>, _>>()?;
        if let Some(next) = result.next_page_token.filter(|token| !token.is_empty()) {
            if next == cursor.page_token {
                return Err(SyncError::Malformed);
            }
            return self.page(cursor.sync_token, next, events);
        }
        let token = result
            .next_sync_token
            .filter(|token| !token.is_empty())
            .ok_or(SyncError::Malformed)?;
        self.page(token, String::new(), events)
    }

    fn list(
        &self,
        context: &TriggerContext,
        sync_token: &str,
        page_token: &str,
    ) -> Result<SyncPage, SyncError> {
        self.client
            .poll_quota
            .wait(context)
            .map_err(SyncError::Cancelled)?;
        let mut query = form_urlencoded::Serializer::new(String::new());
        query.append_pair("maxResults", PAGE_SIZE);
        if !page_token.is_empty() {
            query.append_pair("pageToken", page_token);
        }
        if !sync_token.is_empty() {
            query.append_pair("syncToken", sync_token);
        }
        let path = format!(
            "{}/events?{}",
            calendar_path(&self.calendar_id),
            query.finish()
        );
        let response = self.client.exchange(&self.call, "GET", &path, None);
        context
            .cancellation()
            .check_cancelled()
            .map_err(SyncError::Cancelled)?;
        if response.branch == "invalidResponse" {
            return Err(SyncError::Malformed);
        }
        if response.status == 410 && !sync_token.is_empty() {
            return Err(SyncError::InvalidCursor);
        }
        if response.throttled {
            let delay = parse_retry_after(&response.retry_after_header, SystemTime::now());
            return Err(SyncError::RateLimited(Duration::from_secs_f64(delay)));
        }
        if response.failure.is_some() {
            return Err(SyncError::Unavailable);
        }
        serde_json::from_slice(&response.body).map_err(|_| SyncError::Malformed)
    }

    fn page(
        &self,
        sync_token: String,
        page_token: String,
        events: Vec<TriggerEvent<EventChangedEvent>>,
    ) -> Result<ChangePage, SyncError> {
        let has_more_pages = !page_token.is_empty();
        let token = to_go_json_string(&SyncCursor {
            calendar_id: self.calendar_id.clone(),
            sync_token,
            page_token,
        })
        .map_err(|_| SyncError::Malformed)?;
        Ok(ChangePage {
            token,
            events,
            has_more_pages,
        })
    }
}

fn change_event(calendar_id: &str, event: Event) -> TriggerEvent<EventChangedEvent> {
    let identity = [
        calendar_id,
        &event.id,
        &event.etag,
        &event.updated,
        &event.status,
    ]
    .join("\0");
    let checksum = digest(&SHA256, identity.as_bytes());
    let mut id = String::from("gcal-");
    for byte in &checksum.as_ref()[..16] {
        write!(&mut id, "{byte:02x}").expect("writing to String");
    }

    let created = Rfc3339NanoTimestamp::from_wire(&event.created).ok();
    let updated = Rfc3339NanoTimestamp::from_wire(&event.updated).ok();
    let change_kind = if event.status == "cancelled" {
        EventChangeKind::Cancelled
    } else if matches!((&created, &updated), (Some(created), Some(updated)) if (updated.unix_nanoseconds() - created.unix_nanoseconds()).abs() <= 1_000_000_000)
    {
        EventChangeKind::Created
    } else {
        EventChangeKind::Updated
    };
    TriggerEvent {
        id,
        occurred_at: updated
            .or(created)
            .map(|value| value.to_utc())
            .unwrap_or_else(Rfc3339NanoTimestamp::now_utc),
        payload: EventChangedEvent {
            calendar_id: calendar_id.into(),
            change_kind,
            event,
        },
    }
}
