// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use chrono::{DateTime, SecondsFormat, Utc};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::HashSet;

pub(crate) const SUMMARY_FIELDS: &str = "id,shortLink,name,idBoard,idList,closed,due,dueComplete,start,idLabels,labels,idMembers,pos,url,shortUrl,dateLastActivity";

/// One Trello card. Its list ID is its workflow state.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Card {
    /// Trello card ID.
    pub id: String,
    /// Short code used in the card URL.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub short_link: String,
    /// Card name.
    pub name: String,
    /// Plain-text description on detail reads.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Whether the description exceeded 16384 Unicode characters.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_description_truncated: bool,
    /// Board containing this card.
    pub board_id: String,
    /// List containing this card.
    pub list_id: String,
    /// List name when embedded in a detail response.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub list_name: String,
    /// Whether the card is archived.
    pub is_closed: bool,
    /// Due time in UTC, when present.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub due: Option<String>,
    /// Whether the due date is marked complete.
    pub is_due_complete: bool,
    /// Start time in UTC, when present.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub start: Option<String>,
    /// First 50 distinct label IDs.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub label_ids: Vec<String>,
    /// First 50 label views.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<Label>,
    /// Whether more label IDs exist beyond the bound.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub has_more_labels: bool,
    /// First 50 member IDs.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub member_ids: Vec<String>,
    /// First 50 member profiles on detail reads.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub members: Vec<MemberReference>,
    /// Ordering position within the list. Smaller values appear first.
    pub position: f64,
    /// Web URL, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// Short web URL, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub short_url: String,
    /// Last activity time in UTC, when supplied.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub last_activity_at: Option<String>,
}

/// One board label on a card.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Label {
    /// Label ID.
    pub id: String,
    /// Display name, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Label color, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub color: String,
}

/// A member's public name and Trello identity.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct MemberReference {
    /// Member ID.
    pub id: String,
    /// Full name, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub full_name: String,
    /// Username, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub username: String,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct CardWire {
    id: Option<String>,
    short_link: Option<String>,
    name: Option<String>,
    desc: Option<String>,
    id_board: Option<String>,
    id_list: Option<String>,
    closed: Option<bool>,
    due: Option<String>,
    due_complete: Option<bool>,
    start: Option<String>,
    id_labels: Option<Vec<Value>>,
    labels: Option<Vec<Value>>,
    id_members: Option<Vec<Option<String>>>,
    members: Option<Vec<Option<MemberWire>>>,
    list: Option<ListWire>,
    pos: Option<f64>,
    url: Option<String>,
    short_url: Option<String>,
    date_last_activity: Option<String>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct MemberWire {
    id: Option<String>,
    full_name: Option<String>,
    username: Option<String>,
}

#[derive(Deserialize)]
struct ListWire {
    id: Option<String>,
    name: Option<String>,
}

#[derive(Deserialize)]
struct LabelWire {
    id: Option<String>,
    name: Option<String>,
    color: Option<String>,
}

pub(crate) fn decode_card(value: Value, detail: bool) -> Option<Card> {
    if !value.is_object() {
        return None;
    }
    let wire: CardWire = serde_json::from_value(value).ok()?;
    let id = wire.id.filter(|id| valid_id(id))?;
    let board_id = wire.id_board.filter(|id| valid_id(id))?;
    let list_id = wire.id_list.filter(|id| valid_id(id))?;
    let (label_ids, labels, has_more_labels) = labels(wire.id_labels, wire.labels);
    let member_ids = wire
        .id_members
        .into_iter()
        .flatten()
        .flatten()
        .filter(|id| valid_id(id))
        .take(50)
        .collect();
    let mut card = Card {
        id,
        board_id,
        list_id,
        name: wire.name.unwrap_or_default(),
        short_link: wire
            .short_link
            .filter(|value| {
                value.len() == 8 && value.bytes().all(|byte| byte.is_ascii_alphanumeric())
            })
            .unwrap_or_default(),
        due: optional_time(wire.due.as_deref())?,
        start: optional_time(wire.start.as_deref())?,
        last_activity_at: optional_time(wire.date_last_activity.as_deref())?,
        is_closed: wire.closed.unwrap_or_default(),
        is_due_complete: wire.due_complete.unwrap_or_default(),
        position: wire.pos.unwrap_or_default(),
        url: wire.url.unwrap_or_default(),
        short_url: wire.short_url.unwrap_or_default(),
        label_ids,
        labels,
        has_more_labels,
        member_ids,
        ..Card::default()
    };
    if detail {
        card.description = wire.desc.unwrap_or_default();
        if let Some((boundary, _)) = card.description.char_indices().nth(16_384) {
            card.description.truncate(boundary);
            card.is_description_truncated = true;
        }
        card.list_name = wire
            .list
            .filter(|list| list.id.as_deref() == Some(card.list_id.as_str()))
            .and_then(|list| list.name)
            .unwrap_or_default();
        card.members = wire
            .members
            .into_iter()
            .flatten()
            .flatten()
            .filter_map(|member| {
                let id = member.id.filter(|id| valid_id(id))?;
                Some(MemberReference {
                    id,
                    full_name: member.full_name.unwrap_or_default(),
                    username: member.username.unwrap_or_default(),
                })
            })
            .take(50)
            .collect();
    }
    Some(card)
}

fn labels(ids: Option<Vec<Value>>, views: Option<Vec<Value>>) -> (Vec<String>, Vec<Label>, bool) {
    let mut label_ids = Vec::new();
    let mut labels = Vec::new();
    let mut seen_ids = HashSet::new();
    let mut seen_views = HashSet::new();
    for value in ids.into_iter().flatten().chain(views.into_iter().flatten()) {
        let (id, view) = if let Value::String(id) = value {
            (id, None)
        } else if let Ok(resource) = serde_json::from_value::<LabelWire>(value) {
            let Some(id) = resource.id else { continue };
            (
                id.clone(),
                Some(Label {
                    id,
                    name: resource.name.unwrap_or_default(),
                    color: resource.color.unwrap_or_default(),
                }),
            )
        } else {
            continue;
        };
        if !valid_id(&id) {
            continue;
        }
        let key = id.to_ascii_lowercase();
        if let Some(view) = view
            && labels.len() < 50
            && seen_views.insert(key.clone())
        {
            labels.push(view);
        }
        if seen_ids.insert(key) && label_ids.len() < 50 {
            label_ids.push(id);
        }
    }
    (label_ids, labels, seen_ids.len() > 50)
}

pub(crate) fn valid_id(value: &str) -> bool {
    value.len() == 24 && value.bytes().all(|byte| byte.is_ascii_hexdigit())
}

pub(crate) fn optional_time(value: Option<&str>) -> Option<Option<String>> {
    match value {
        None | Some("") => Some(None),
        Some(value) => {
            let formatted = parse_time(value)?.to_rfc3339_opts(SecondsFormat::Nanos, true);
            Some(Some(format!(
                "{}Z",
                formatted
                    .trim_end_matches('Z')
                    .trim_end_matches('0')
                    .trim_end_matches('.')
            )))
        }
    }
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
