// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::client::RequestError;
use crate::tickets::{TicketWire, parse_time};
use crate::{Client, Ticket, TicketChangedTrigger};
use chrono::{DateTime, SecondsFormat, TimeDelta, Utc};
use dex_connectors_sdk::{
    Call, ConnectionRef, FailureKind, Rfc3339NanoTimestamp, ValidationError,
    pollingtrigger::new_trigger_credential_call,
    trigger::{TriggerContext, TriggerEvent},
};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashSet,
    sync::Arc,
    time::{Duration, Instant, SystemTime},
};

const PAGE_SIZE: usize = 100;
const LAST_PAGE: u32 = 300;
const OVERLAP: TimeDelta = TimeDelta::minutes(1);
const MAX_DELIVERED: usize = 1500;

/// Kind of a ticket change, derived from its creation time and the binding's cursor.
#[derive(Clone, Copy, Debug, Deserialize, Eq, Hash, PartialEq, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum TicketChangeKind {
    /// The ticket is new in the current polling window.
    Created,
    /// A previously created ticket has a new version.
    Updated,
}

/// Filters which ticket changes start a Flow. Filtered changes still advance the cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TicketChangedTriggerConfiguration {
    /// Change kinds to deliver. Empty delivers both.
    pub change_kinds: Vec<TicketChangeKind>,
}

impl TicketChangedTriggerConfiguration {
    /// Reject repeated change kinds before starting the poller.
    pub fn validate(&self) -> Result<(), ValidationError> {
        let unique: HashSet<_> = self.change_kinds.iter().collect();
        if unique.len() != self.change_kinds.len() {
            return Err(ValidationError::new(
                "Freshdesk ticketChanged repeats a change kind",
            ));
        }
        Ok(())
    }

    fn delivers(&self, kind: TicketChangeKind) -> bool {
        self.change_kinds.is_empty() || self.change_kinds.contains(&kind)
    }
}

/// The observed version of a Freshdesk ticket.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct TicketChangedEvent {
    /// Derived creation or update kind.
    pub change_kind: TicketChangeKind,
    /// Ticket as listed by Freshdesk. Use getTicket for its description and conversations.
    pub ticket: Ticket,
}

pub(super) struct TicketChangeFetcher {
    pub(super) client: Arc<Client>,
    call: Call<'static>,
    configuration: TicketChangedTriggerConfiguration,
}

#[derive(Debug)]
pub(super) enum FetchError {
    InvalidCursor,
    RateLimited(Duration),
    Failed,
}

pub(super) struct ChangePage {
    pub(super) token: String,
    pub(super) events: Vec<TriggerEvent<TicketChangedEvent>>,
    pub(super) more: bool,
}

impl TicketChangeFetcher {
    pub(super) fn new(
        client: Arc<Client>,
        connection: &ConnectionRef,
        configuration: TicketChangedTriggerConfiguration,
    ) -> Result<Self, ValidationError> {
        let call =
            new_trigger_credential_call(connection, &TicketChangedTrigger::definition().trigger)?;
        Ok(Self {
            client,
            call,
            configuration,
        })
    }

    pub(super) fn fetch(
        &self,
        context: &TriggerContext,
        token: Option<&str>,
    ) -> Result<ChangePage, FetchError> {
        match token {
            None => self.seed(context),
            Some(token) => self.fetch_page(context, Position::decode(token)?),
        }
    }

    fn seed(&self, context: &TriggerContext) -> Result<ChangePage, FetchError> {
        let baseline = DateTime::<Utc>::from(SystemTime::now());
        let baseline = DateTime::from_timestamp_secs(baseline.timestamp()).expect("current date");
        let (mut cursor, server_time) = self.seed_window(context, baseline)?;
        if let Some(server_time) = server_time
            && (server_time - baseline).abs() > TimeDelta::seconds(2)
        {
            cursor = self.seed_window(context, server_time)?.0;
        }
        Ok(ChangePage {
            token: cursor.encode()?,
            events: Vec::new(),
            more: false,
        })
    }

    fn seed_window(
        &self,
        context: &TriggerContext,
        baseline: DateTime<Utc>,
    ) -> Result<(Cursor, Option<DateTime<Utc>>), FetchError> {
        let mut cursor = Cursor::default();
        let mut since = baseline;
        let mut server_time = None;
        for index in 1..=15 {
            let listed = self.list(context, baseline - OVERLAP, index)?;
            if index == 1 {
                server_time = listed.server_time;
            }
            for ticket in listed.tickets {
                since = since.max(ticket.updated);
                cursor.delivered.push(ticket.key());
            }
            if !listed.more {
                break;
            }
        }
        cursor.updated_since = format_seconds(since);
        let (delivered, overflow) = prune(cursor.delivered, since - OVERLAP);
        cursor.delivered = delivered;
        cursor.floor = format_floor(overflow, since);
        Ok((cursor, server_time))
    }

    fn fetch_page(
        &self,
        context: &TriggerContext,
        position: Position,
    ) -> Result<ChangePage, FetchError> {
        let listed = self.list(context, position.window, position.page)?;
        let mut events = Vec::new();
        let mut next = Cursor::default();
        let mut since = position.since;
        let creation_floor = position.window.min(since - OVERLAP);
        let mut delivered: HashSet<_> = position.cursor.delivered.iter().cloned().collect();
        let delivered_ids: HashSet<_> = position
            .cursor
            .delivered
            .iter()
            .filter_map(|key| key.split_once('@')?.0.parse::<i64>().ok())
            .collect();
        next.delivered = position.cursor.delivered;
        let last = listed.tickets.last().map(|row| row.updated);
        let is_last_served = position.page >= LAST_PAGE && listed.tickets.len() == PAGE_SIZE;
        for row in listed.tickets {
            if row.updated < position.window {
                continue;
            }
            let key = row.key();
            if !delivered.insert(key.clone()) {
                continue;
            }
            next.delivered.push(key);
            since = since.max(row.updated);
            let kind = if row.created >= creation_floor && !delivered_ids.contains(&row.ticket.id) {
                TicketChangeKind::Created
            } else {
                TicketChangeKind::Updated
            };
            if self.configuration.delivers(kind) {
                events.push(row.event(kind)?);
            }
        }
        next.updated_since = format_seconds(since);
        let mut floor = position.floor;
        let mut more = false;
        let mut window = steady_start(since, floor);
        if is_last_served {
            more = true;
            floor = Some(position.window + TimeDelta::seconds(1));
            window = steady_start(since, floor);
        } else if listed.more
            && let Some(last) = last
        {
            more = true;
            if last > position.window {
                window = last;
                next.window_start = format_seconds(last);
            } else {
                window = position.window;
                next.window_start = format_seconds(window);
                next.page = position.page + 1;
            }
        } else if let Some(server_time) = listed.server_time {
            let settled = server_time - OVERLAP - TimeDelta::seconds(12);
            floor = Some(floor.map_or(settled, |previous| previous.max(settled)));
            window = steady_start(since, floor);
        }
        let prune_from = window.min(steady_start(since, floor));
        let (delivered, overflow) = prune(next.delivered, prune_from);
        next.delivered = delivered;
        next.floor = format_floor(floor.max(overflow), since);
        Ok(ChangePage {
            token: next.encode()?,
            events,
            more,
        })
    }

    fn list(
        &self,
        context: &TriggerContext,
        window: DateTime<Utc>,
        page: u32,
    ) -> Result<TicketListPage, FetchError> {
        self.client
            .poll_quota
            .wait(context)
            .map_err(|_| FetchError::Failed)?;
        let key = self
            .client
            .resolve(&self.call)
            .map_err(|_| FetchError::Failed)?;
        let exchange = self.client.exchange(
            "GET",
            "/tickets",
            &[
                ("updated_since", &format_seconds(window)),
                ("order_by", "updated_at"),
                ("order_type", "asc"),
                ("per_page", "100"),
                ("page", &page.to_string()),
            ],
            None,
            &key,
            Instant::now() + Duration::from_secs(12),
        );
        if let Some(error) = exchange.error {
            return Err(match error {
                RequestError::Retry(FailureKind::RateLimit, _, delay) => {
                    FetchError::RateLimited(Duration::from_secs_f64(delay))
                }
                RequestError::Branch(_, FailureKind::Validation, _) if exchange.status == 400 => {
                    FetchError::InvalidCursor
                }
                _ => FetchError::Failed,
            });
        }
        let wire: Option<Vec<TicketWire>> =
            serde_json::from_slice(&exchange.reply.body).map_err(|_| FetchError::Failed)?;
        let wire = wire.unwrap_or_default();
        if wire.len() > PAGE_SIZE {
            return Err(FetchError::Failed);
        }
        let tickets = wire
            .into_iter()
            .map(|wire| {
                let ticket = wire.decode()?;
                Some(TimedTicket {
                    created: parse_time(&ticket.created_at)?,
                    updated: parse_time(&ticket.updated_at)?,
                    ticket,
                })
            })
            .collect::<Option<Vec<_>>>()
            .ok_or(FetchError::Failed)?;
        Ok(TicketListPage {
            tickets,
            more: exchange.reply.has_next_page(),
            server_time: exchange.reply.date().map(DateTime::<Utc>::from),
        })
    }
}

struct TicketListPage {
    tickets: Vec<TimedTicket>,
    more: bool,
    server_time: Option<DateTime<Utc>>,
}

struct TimedTicket {
    ticket: Ticket,
    created: DateTime<Utc>,
    updated: DateTime<Utc>,
}

impl TimedTicket {
    fn key(&self) -> String {
        format!("{}@{}", self.ticket.id, self.updated.timestamp())
    }

    fn event(self, kind: TicketChangeKind) -> Result<TriggerEvent<TicketChangedEvent>, FetchError> {
        let occurred_at = Rfc3339NanoTimestamp::from_wire(&self.ticket.updated_at)
            .map_err(|_| FetchError::Failed)?;
        Ok(TriggerEvent {
            id: format!(
                "freshdesk-ticket-{}-{}",
                self.ticket.id,
                self.updated.timestamp()
            ),
            occurred_at,
            payload: TicketChangedEvent {
                change_kind: kind,
                ticket: self.ticket,
            },
        })
    }
}

#[derive(Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct Cursor {
    updated_since: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    window_start: String,
    #[serde(default, skip_serializing_if = "is_zero")]
    page: u32,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    floor: String,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    delivered: Vec<String>,
}

impl Cursor {
    fn encode(self) -> Result<String, FetchError> {
        serde_json::to_string(&self).map_err(|_| FetchError::Failed)
    }
}

struct Position {
    cursor: Cursor,
    since: DateTime<Utc>,
    floor: Option<DateTime<Utc>>,
    window: DateTime<Utc>,
    page: u32,
}

impl Position {
    fn decode(token: &str) -> Result<Self, FetchError> {
        let cursor: Cursor = serde_json::from_str(token).map_err(|_| FetchError::InvalidCursor)?;
        let since = cursor_stamp(&cursor.updated_since)?;
        let floor = (!cursor.floor.is_empty())
            .then(|| cursor_stamp(&cursor.floor))
            .transpose()?;
        let mut window = steady_start(since, floor);
        let mut page = 1;
        if cursor.page != 0 || !cursor.window_start.is_empty() {
            window = cursor_stamp(&cursor.window_start)?;
            if window > since || cursor.page == 1 || cursor.page > LAST_PAGE {
                return Err(FetchError::InvalidCursor);
            }
            if cursor.page == 0 {
                window = window.max(floor.unwrap_or(window));
            } else {
                page = cursor.page;
            }
        }
        Ok(Self {
            cursor,
            since,
            floor,
            window,
            page,
        })
    }
}

fn cursor_stamp(value: &str) -> Result<DateTime<Utc>, FetchError> {
    parse_time(value)
        .filter(|time| format_seconds(*time) == value)
        .ok_or(FetchError::InvalidCursor)
}

fn is_zero(value: &u32) -> bool {
    *value == 0
}

fn format_seconds(time: DateTime<Utc>) -> String {
    time.to_rfc3339_opts(SecondsFormat::Secs, true)
}

fn steady_start(since: DateTime<Utc>, floor: Option<DateTime<Utc>>) -> DateTime<Utc> {
    let start = since - OVERLAP;
    floor.map_or(start, |floor| start.max(floor))
}

fn format_floor(floor: Option<DateTime<Utc>>, since: DateTime<Utc>) -> String {
    floor
        .filter(|floor| *floor > since - OVERLAP)
        .map(format_seconds)
        .unwrap_or_default()
}

fn prune(keys: Vec<String>, window: DateTime<Utc>) -> (Vec<String>, Option<DateTime<Utc>>) {
    let mut seen = HashSet::new();
    let mut kept: Vec<_> = keys
        .into_iter()
        .filter_map(|key| {
            let second: i64 = key.split_once('@')?.1.parse().ok()?;
            (second >= window.timestamp() && seen.insert(key.clone())).then_some((second, key))
        })
        .collect();
    kept.sort_by_key(|entry| entry.0);
    let mut floor = None;
    let mut index = kept.len().saturating_sub(MAX_DELIVERED);
    if index > 0 {
        let boundary = kept[index].0;
        let earliest = if kept[index - 1].0 == boundary {
            boundary.saturating_add(1)
        } else {
            boundary
        };
        floor = DateTime::from_timestamp_secs(earliest);
        index = kept.partition_point(|(second, _)| *second < earliest);
    }
    (
        kept.into_iter().skip(index).map(|(_, key)| key).collect(),
        floor,
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cursor_uses_floor_except_when_repeating_an_offset_page() {
        let token = r#"{"updatedSince":"2026-01-01T12:00:20Z","floor":"2026-01-01T12:00:15Z","windowStart":"2026-01-01T12:00:10Z","page":2}"#;
        let position = Position::decode(token).unwrap();
        assert_eq!(position.page, 2);
        assert_eq!(format_seconds(position.window), "2026-01-01T12:00:10Z");
        let position = Position::decode(&token.replace(r#","page":2"#, "")).unwrap();
        assert_eq!(position.page, 1);
        assert_eq!(format_seconds(position.window), "2026-01-01T12:00:15Z");
        assert!(Position::decode(&token.replace(r#""page":2"#, r#""page":301"#)).is_err());
    }

    #[test]
    fn pruned_window_moves_past_any_partially_forgotten_second() {
        let window = DateTime::from_timestamp_secs(100).unwrap();
        let mut keys: Vec<_> = (1..=MAX_DELIVERED).map(|id| format!("{id}@100")).collect();
        keys.push("2000@101".into());
        let (kept, floor) = prune(keys, window);
        assert_eq!(kept, ["2000@101"]);
        assert_eq!(floor, DateTime::from_timestamp_secs(101));
    }
}
