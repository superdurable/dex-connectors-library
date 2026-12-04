// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use chrono::{DateTime, SecondsFormat, Utc};
use serde::{Deserialize, Deserializer, Serialize};

/// Selected Freshdesk ticket fields, with statuses and priorities kept as provider integers.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Ticket {
    /// Freshdesk ticket ID.
    pub id: i64,
    /// Ticket subject.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub subject: String,
    /// Plain-text description. Search leaves it empty.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Whether the description was truncated.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_description_truncated: bool,
    /// Freshdesk integer status.
    pub status: i64,
    /// Freshdesk integer priority.
    pub priority: i64,
    /// Channel that created the ticket.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub source: i64,
    /// Account-defined ticket type.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub r#type: String,
    /// Requesting contact ID.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub requester_id: i64,
    /// Assigned agent ID, or zero if unassigned.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub responder_id: i64,
    /// Assigned group ID, or zero if unassigned.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub group_id: i64,
    /// Requester's company ID, or zero.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub company_id: i64,
    /// Product ID, or zero.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub product_id: i64,
    /// Ticket tags when supplied by the provider.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub tags: Vec<String>,
    /// Whether the ticket was escalated.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_escalated: bool,
    /// Whether the ticket was marked as spam.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_spam: bool,
    /// Creation time in UTC.
    pub created_at: String,
    /// Last update time in UTC.
    pub updated_at: String,
    /// Resolution deadline, when supplied.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub due_by: Option<String>,
    /// First response deadline, when supplied.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub first_response_due_by: Option<String>,
}
/// The contact requesting support on a ticket.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct TicketRequester {
    /// Freshdesk contact ID.
    pub id: i64,
    /// Contact name.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Primary email when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub email: String,
}
/// A note or reply on a Freshdesk ticket.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct TicketConversation {
    /// Conversation ID.
    pub id: i64,
    /// Containing ticket ID, when supplied.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub ticket_id: i64,
    /// Agent or contact who wrote the conversation.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub user_id: i64,
    /// Freshdesk conversation type.
    pub source: i64,
    /// Whether the conversation is visible only to agents.
    pub is_private: bool,
    /// Whether the conversation came from outside the portal.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_incoming: bool,
    /// Plain-text body.
    pub body: String,
    /// Whether the body was truncated.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_body_truncated: bool,
    /// Creation time in UTC.
    pub created_at: String,
}

const ZERO_TIME: &str = "0001-01-01T00:00:00Z";
const MAX_TEXT_BYTES: usize = 16 << 10;

impl Default for Ticket {
    fn default() -> Self {
        Self {
            id: 0,
            subject: String::new(),
            description: String::new(),
            is_description_truncated: false,
            status: 0,
            priority: 0,
            source: 0,
            r#type: String::new(),
            requester_id: 0,
            responder_id: 0,
            group_id: 0,
            company_id: 0,
            product_id: 0,
            tags: Vec::new(),
            is_escalated: false,
            is_spam: false,
            created_at: ZERO_TIME.into(),
            updated_at: ZERO_TIME.into(),
            due_by: None,
            first_response_due_by: None,
        }
    }
}

#[derive(Deserialize)]
pub(crate) struct TicketWire {
    #[serde(default, deserialize_with = "null_as_default")]
    pub(crate) id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    subject: String,
    #[serde(default, deserialize_with = "null_as_default")]
    description_text: String,
    #[serde(default, deserialize_with = "null_as_default")]
    status: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    priority: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    source: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    #[serde(rename = "type")]
    ticket_type: String,
    #[serde(default, deserialize_with = "null_as_default")]
    requester_id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    responder_id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    group_id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    company_id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    product_id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    tags: Vec<String>,
    #[serde(default, deserialize_with = "null_as_default")]
    is_escalated: bool,
    #[serde(default, deserialize_with = "null_as_default")]
    spam: bool,
    #[serde(default, deserialize_with = "null_as_default")]
    created_at: String,
    #[serde(default, deserialize_with = "null_as_default")]
    updated_at: String,
    #[serde(default, deserialize_with = "null_as_default")]
    due_by: String,
    #[serde(default, deserialize_with = "null_as_default")]
    fr_due_by: String,
}

#[derive(Deserialize)]
pub(crate) struct RequesterWire {
    #[serde(default, deserialize_with = "null_as_default")]
    pub(crate) id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    pub(crate) name: String,
    #[serde(default, deserialize_with = "null_as_default")]
    pub(crate) email: String,
}

#[derive(Deserialize)]
pub(crate) struct ConversationWire {
    #[serde(default, deserialize_with = "null_as_default")]
    pub(crate) id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    ticket_id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    user_id: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    source: i64,
    #[serde(default, deserialize_with = "null_as_default")]
    private: bool,
    #[serde(default, deserialize_with = "null_as_default")]
    incoming: bool,
    #[serde(default, deserialize_with = "null_as_default")]
    body_text: String,
    #[serde(default, deserialize_with = "null_as_default")]
    created_at: String,
}

impl TicketWire {
    pub(crate) fn decode(self) -> Option<Ticket> {
        if self.id <= 0 || self.status <= 0 {
            return None;
        }
        let (description, is_description_truncated) = truncate_text(self.description_text);
        let due_by = optional_time(&self.due_by)?;
        let first_response_due_by = optional_time(&self.fr_due_by)?;
        Some(Ticket {
            id: self.id,
            subject: self.subject,
            description,
            is_description_truncated,
            status: self.status,
            priority: self.priority,
            source: self.source,
            r#type: self.ticket_type,
            requester_id: self.requester_id,
            responder_id: self.responder_id,
            group_id: self.group_id,
            company_id: self.company_id,
            product_id: self.product_id,
            tags: self.tags,
            is_escalated: self.is_escalated,
            is_spam: self.spam,
            created_at: format_time(parse_time(&self.created_at)?),
            updated_at: format_time(parse_time(&self.updated_at)?),
            due_by,
            first_response_due_by,
        })
    }
}

impl ConversationWire {
    pub(crate) fn decode(self) -> Option<(DateTime<Utc>, TicketConversation)> {
        if self.id <= 0 {
            return None;
        }
        let created_at = parse_time(&self.created_at)?;
        let (body, is_body_truncated) = truncate_text(self.body_text);
        Some((
            created_at,
            TicketConversation {
                id: self.id,
                ticket_id: self.ticket_id,
                user_id: self.user_id,
                source: self.source,
                is_private: self.private,
                is_incoming: self.incoming,
                body,
                is_body_truncated,
                created_at: format_time(created_at),
            },
        ))
    }
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}

fn null_as_default<'de, D: Deserializer<'de>, T: Default + Deserialize<'de>>(
    decoder: D,
) -> Result<T, D::Error> {
    Ok(Option::deserialize(decoder)?.unwrap_or_default())
}

fn optional_time(text: &str) -> Option<Option<String>> {
    if text.is_empty() {
        return Some(None);
    }
    Some(Some(format_time(parse_time(text)?)))
}

pub(crate) fn parse_time(text: &str) -> Option<DateTime<Utc>> {
    if text.as_bytes().get(10) != Some(&b'T') || text.ends_with('z') {
        return None;
    }
    let (date, offset) = text.split_at_checked(19)?;
    let parsed = match offset.find(['+', '-']) {
        Some(position) => {
            let zone = offset.get(position..)?;
            let (hours, minutes) = zone.get(1..)?.split_once(':')?;
            let (hours, minutes) = (hours.parse::<i64>().ok()?, minutes.parse::<i64>().ok()?);
            if zone.len() != 6 || !(0..=24).contains(&hours) || !(0..=60).contains(&minutes) {
                return None;
            }
            let fraction = offset.get(..position)?.replace(',', ".");
            let wall = DateTime::parse_from_rfc3339(&format!("{date}{fraction}Z")).ok()?;
            let sign = if zone.starts_with('+') { 1 } else { -1 };
            wall.checked_sub_signed(chrono::TimeDelta::minutes(sign * (hours * 60 + minutes)))?
        }
        None => DateTime::parse_from_rfc3339(&text.replace(',', ".")).ok()?,
    };
    (parsed.timestamp_subsec_nanos() < 1_000_000_000).then(|| parsed.with_timezone(&Utc))
}

fn format_time(value: DateTime<Utc>) -> String {
    let formatted = value.to_rfc3339_opts(SecondsFormat::Nanos, true);
    format!(
        "{}Z",
        formatted
            .trim_end_matches('Z')
            .trim_end_matches('0')
            .trim_end_matches('.')
    )
}

fn truncate_text(mut value: String) -> (String, bool) {
    let is_truncated = value.len() > MAX_TEXT_BYTES;
    if is_truncated {
        value.truncate(value.floor_char_boundary(MAX_TEXT_BYTES));
    }
    (value, is_truncated)
}

impl Default for TicketConversation {
    fn default() -> Self {
        Self {
            id: 0,
            ticket_id: 0,
            user_id: 0,
            source: 0,
            is_private: false,
            is_incoming: false,
            body: String::new(),
            is_body_truncated: false,
            created_at: ZERO_TIME.into(),
        }
    }
}

pub(crate) fn decode_ticket(body: &[u8], expected: Option<i64>) -> Option<Ticket> {
    let ticket = serde_json::from_slice::<TicketWire>(body).ok()?.decode()?;
    if expected.is_some_and(|id| id != ticket.id) {
        return None;
    }
    Some(ticket)
}
