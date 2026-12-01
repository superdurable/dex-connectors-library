// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use chrono::{DateTime, SecondsFormat, Utc};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};

/// Full CRM record or partial search summary, including original provider fields.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct CRMObject {
    /// Person, organization, or deal collection.
    pub object_type: String,
    /// Positive decimal record ID.
    pub id: String,
    /// Person or organization name, or deal title.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Owning user's ID.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub owner_id: String,
    /// Linked organization ID.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub organization_id: String,
    /// Linked person ID.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub person_id: String,
    /// Deal pipeline ID.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub pipeline_id: String,
    /// Deal stage ID.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub stage_id: String,
    /// Provider status for a deal.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub status: String,
    /// Person email addresses, primary addresses first for full records.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub emails: Vec<String>,
    /// UTC creation time, when sent in RFC 3339 format.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub add_time: String,
    /// UTC update time, when sent in RFC 3339 format.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub update_time: String,
    /// Whether the record is a search summary.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_partial: bool,
    /// Original standard JSON fields.
    #[serde(default, skip_serializing_if = "Map::is_empty")]
    pub fields: Map<String, Value>,
    /// Original custom field JSON values, keyed by the provider field ID.
    #[serde(default, skip_serializing_if = "Map::is_empty")]
    pub custom_fields: Map<String, Value>,
}

/// One page of records, in provider order.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ObjectPage {
    /// Person, organization, or deal collection.
    pub object_type: String,
    /// Records in this page, empty when none were returned.
    pub objects: Vec<CRMObject>,
    /// Cursor for the next page, empty on the last page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

pub(crate) fn valid_id(id: &str) -> bool {
    (1..=19).contains(&id.len()) && !id.starts_with('0') && id.bytes().all(|c| c.is_ascii_digit())
}

pub(crate) fn valid_cursor(cursor: &str) -> bool {
    cursor.len() <= 1000
        && cursor
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || b"_-=+/.".contains(&c))
}

pub(crate) fn timestamp(text: &str) -> Option<DateTime<Utc>> {
    // Go accepts comma fractions and offsets through 24:60.
    let (date, offset) = text
        .get(..19)
        .filter(|_| text.is_char_boundary(19))
        .and_then(|date| text.get(19..).map(|offset| (date, offset)))?;
    let sign = offset.find(['+', '-']);
    let parsed = match sign {
        Some(position) => {
            let zone = offset.get(position..)?;
            let (hours, minutes) = zone.get(1..)?.split_once(':')?;
            let (hours, minutes) = (hours.parse::<i64>().ok()?, minutes.parse::<i64>().ok()?);
            if zone.len() != 6 || !(0..=24).contains(&hours) || !(0..=60).contains(&minutes) {
                return None;
            }
            let fraction = offset.get(..position)?.replace(',', ".");
            let wall = DateTime::parse_from_rfc3339(&format!("{date}{fraction}Z")).ok()?;
            let direction = if zone.starts_with('+') { 1 } else { -1 };
            wall.checked_sub_signed(chrono::TimeDelta::minutes(
                direction * (hours * 60 + minutes),
            ))?
        }
        None => DateTime::parse_from_rfc3339(&text.replace(',', ".")).ok()?,
    };
    (parsed.timestamp_subsec_nanos() < 1_000_000_000).then(|| parsed.with_timezone(&Utc))
}

fn output_time(fields: &Map<String, Value>, key: &str) -> String {
    timestamp(&text(fields, key)).map_or_else(String::new, |time| {
        let iso = time.to_rfc3339_opts(SecondsFormat::Nanos, true);
        format!(
            "{}Z",
            iso.trim_end_matches('Z')
                .trim_end_matches('0')
                .trim_end_matches('.')
        )
    })
}

pub(crate) fn envelope(body: &[u8]) -> Option<(Value, String)> {
    let mut document: Map<String, Value> = serde_json::from_slice(body).ok()?;
    if document.get("success")?.as_bool()? != true {
        return None;
    }
    let extra = document.remove("additional_data").unwrap_or_default();
    let cursor = if extra.is_null() {
        ""
    } else {
        match extra.as_object()?.get("next_cursor") {
            None | Some(Value::Null) => "",
            Some(cursor) => cursor.as_str()?,
        }
    };
    let data = document.remove("data")?;
    (!data.is_null()).then(|| (data, cursor.to_owned()))
}

pub(crate) fn page(body: &[u8], object_type: &str, partial: bool) -> Option<ObjectPage> {
    let (mut data, next_cursor) = envelope(body)?;
    if !valid_cursor(&next_cursor) {
        return None;
    }
    let rows = if partial {
        data.as_object_mut()?.remove("items").unwrap_or_default()
    } else {
        data
    };
    let objects = if partial && rows.is_null() {
        Vec::new()
    } else {
        let Value::Array(rows) = rows else {
            return None;
        };
        rows.into_iter()
            .map(|mut row| {
                if partial {
                    row = row.as_object_mut()?.remove("item")?;
                }
                record(row, object_type, partial)
            })
            .collect::<Option<_>>()?
    };
    Some(ObjectPage {
        object_type: object_type.into(),
        objects,
        next_cursor,
    })
}

fn id(value: Option<&Value>) -> Option<String> {
    match value {
        None | Some(Value::Null) => Some(String::new()),
        Some(Value::String(value)) => {
            (valid_id(value) && value.parse::<i64>().is_ok()).then(|| value.clone())
        }
        Some(Value::Number(value)) => value.as_i64().filter(|id| *id > 0).map(|id| id.to_string()),
        _ => None,
    }
}

fn text(fields: &Map<String, Value>, key: &str) -> String {
    fields
        .get(key)
        .and_then(Value::as_str)
        .unwrap_or_default()
        .into()
}

fn linked_id(fields: &Map<String, Value>, key: &str) -> Option<String> {
    match fields.get(key) {
        None | Some(Value::Null) => Some(String::new()),
        Some(value) => id(value.as_object()?.get("id")),
    }
}

pub(crate) fn record(value: Value, object_type: &str, partial: bool) -> Option<CRMObject> {
    let Value::Object(mut fields) = value else {
        return None;
    };
    let record_id = id(fields.get("id"))?;
    if record_id.is_empty() {
        return None;
    }
    let is_deal = object_type == "deals";
    let mut object = CRMObject {
        object_type: object_type.into(),
        id: record_id,
        name: text(&fields, if is_deal { "title" } else { "name" }),
        status: if is_deal {
            text(&fields, "status")
        } else {
            String::new()
        },
        is_partial: partial,
        ..CRMObject::default()
    };
    if partial {
        object.owner_id = linked_id(&fields, "owner")?;
        object.organization_id = linked_id(&fields, "organization")?;
        object.person_id = linked_id(&fields, "person")?;
        object.stage_id = linked_id(&fields, "stage")?;
    } else {
        if let Some(custom_fields) = fields.remove("custom_fields") {
            match custom_fields {
                Value::Null => {}
                Value::Object(custom_fields) => object.custom_fields = custom_fields,
                _ => return None,
            }
        }
        object.owner_id = id(fields.get("owner_id"))?;
        if object_type != "organizations" {
            object.organization_id = id(fields.get("org_id"))?;
        }
        if is_deal {
            object.person_id = id(fields.get("person_id"))?;
            object.pipeline_id = id(fields.get("pipeline_id"))?;
            object.stage_id = id(fields.get("stage_id"))?;
        }
        object.add_time = output_time(&fields, "add_time");
        object.update_time = output_time(&fields, "update_time");
    }
    if object_type == "persons" {
        object.emails = emails(fields.get("emails"), partial).unwrap_or_default();
    }
    object.fields = fields;
    Some(object)
}

fn emails(value: Option<&Value>, partial: bool) -> Option<Vec<String>> {
    let mut primary = Vec::new();
    let mut others = Vec::new();
    for entry in value?.as_array()? {
        if partial {
            others.push(if entry.is_null() {
                String::new()
            } else {
                entry.as_str()?.into()
            });
            continue;
        }
        if entry.is_null() {
            continue;
        }
        let entry = entry.as_object()?;
        let address = match entry.get("value") {
            Some(value) if !value.is_null() => value.as_str()?,
            _ => "",
        };
        let is_primary = match entry.get("primary") {
            Some(value) if !value.is_null() => value.as_bool()?,
            _ => false,
        };
        if !address.is_empty() {
            let destination = if is_primary {
                &mut primary
            } else {
                &mut others
            };
            destination.push(address.into());
        }
    }
    primary.extend(others);
    Some(primary)
}
