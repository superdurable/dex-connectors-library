// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{DateRange, Page, PageProperty, Parent};
use serde::Deserialize;
use serde::de::{DeserializeOwned, Deserializer};
use std::collections::BTreeMap;

pub(crate) fn parse_id(value: &str) -> Option<String> {
    let value = value.trim();
    if value.len() > 2048 {
        return None;
    }
    if let Some(id) = canonical_id(value) {
        return Some(id);
    }
    let url = url::Url::parse(value).ok()?;
    let host = url.host_str()?;
    if url.scheme() != "https"
        || !["notion.so", "notion.com", "notion.site"]
            .iter()
            .any(|domain| {
                host == *domain
                    || host
                        .strip_suffix(domain)
                        .is_some_and(|prefix| prefix.ends_with('.'))
            })
    {
        return None;
    }
    let decoded = percent_encoding::percent_decode_str(url.path())
        .decode_utf8()
        .ok()?;
    let last = decoded.trim_end_matches('/').rsplit('/').next()?;
    if let Some(id) = canonical_id(last) {
        return Some(id);
    }
    let compact = last.replace('-', "");
    canonical_id(compact.get(compact.len().checked_sub(32)?..)?)
}

fn canonical_id(value: &str) -> Option<String> {
    if value.len() == 36
        && !value.bytes().enumerate().all(|(index, byte)| {
            if [8, 13, 18, 23].contains(&index) {
                byte == b'-'
            } else {
                byte.is_ascii_hexdigit()
            }
        })
    {
        return None;
    }
    let compact = if value.len() == 36 {
        value.replace('-', "")
    } else {
        value.to_owned()
    };
    if compact.len() != 32 || !compact.bytes().all(|byte| byte.is_ascii_hexdigit()) {
        return None;
    }
    let lower = compact.to_ascii_lowercase();
    Some(format!(
        "{}-{}-{}-{}-{}",
        &lower[..8],
        &lower[8..12],
        &lower[12..16],
        &lower[16..20],
        &lower[20..]
    ))
}

pub(crate) fn cursor(value: &str) -> Option<&str> {
    let trimmed = value.trim();
    (trimmed.len() <= 1024 && trimmed.bytes().all(|byte| byte.is_ascii_graphic()))
        .then_some(trimmed)
}

pub(crate) fn from_null<'de, D: Deserializer<'de>, T: Default + DeserializeOwned>(
    decoder: D,
) -> Result<T, D::Error> {
    Ok(Option::<T>::deserialize(decoder)?.unwrap_or_default())
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct PageRecord {
    #[serde(deserialize_with = "from_null")]
    object: String,
    #[serde(deserialize_with = "from_null")]
    id: String,
    #[serde(deserialize_with = "from_null")]
    url: String,
    #[serde(deserialize_with = "from_null")]
    parent: ParentRecord,
    #[serde(deserialize_with = "from_null")]
    created_time: String,
    #[serde(deserialize_with = "from_null")]
    last_edited_time: String,
    #[serde(deserialize_with = "from_null")]
    in_trash: bool,
    #[serde(deserialize_with = "from_null")]
    archived: bool,
    #[serde(deserialize_with = "from_null")]
    properties: BTreeMap<String, PropertyRecord>,
}

impl PageRecord {
    pub(crate) fn output(self) -> Option<Page> {
        if self.object != "page" {
            return None;
        }
        let id = parse_id(&self.id)?;
        let properties = self
            .properties
            .into_iter()
            .map(|(name, value)| (name, value.output(true)))
            .collect();
        Some(Page {
            id,
            url: self.url,
            title: title_of(&properties),
            parent: self.parent.output(),
            created_time: self.created_time,
            last_edited_time: self.last_edited_time,
            in_trash: self.in_trash,
            archived: self.archived,
            properties,
        })
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct ParentRecord {
    #[serde(rename = "type", deserialize_with = "from_null")]
    kind: String,
    #[serde(deserialize_with = "from_null")]
    data_source_id: String,
    #[serde(deserialize_with = "from_null")]
    database_id: String,
    #[serde(deserialize_with = "from_null")]
    page_id: String,
    #[serde(deserialize_with = "from_null")]
    block_id: String,
}

impl ParentRecord {
    pub(crate) fn output(self) -> Parent {
        let (id, database_id) = match self.kind.as_str() {
            "data_source_id" => (self.data_source_id, self.database_id),
            "database_id" => (self.database_id, String::new()),
            "page_id" => (self.page_id, String::new()),
            "block_id" => (self.block_id, String::new()),
            _ => (String::new(), String::new()),
        };
        Parent {
            kind: self.kind,
            id: canonical_id(id.trim()).unwrap_or(id),
            database_id: canonical_id(database_id.trim()).unwrap_or(database_id),
        }
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct RichText {
    #[serde(deserialize_with = "from_null")]
    plain_text: String,
}

pub(crate) fn plain_text(records: Vec<RichText>) -> String {
    records
        .into_iter()
        .map(|record| record.plain_text)
        .collect()
}

pub(crate) fn title_of(properties: &BTreeMap<String, PageProperty>) -> String {
    properties
        .values()
        .find(|property| property.kind == "title")
        .map(|property| property.text.clone())
        .unwrap_or_default()
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct PropertyRecord {
    #[serde(deserialize_with = "from_null")]
    id: String,
    #[serde(rename = "type", deserialize_with = "from_null")]
    kind: String,
    #[serde(deserialize_with = "from_null")]
    title: Vec<RichText>,
    #[serde(deserialize_with = "from_null")]
    rich_text: Vec<RichText>,
    number: Option<f64>,
    checkbox: Option<bool>,
    select: Option<Named>,
    status: Option<Named>,
    #[serde(deserialize_with = "from_null")]
    multi_select: Vec<Named>,
    date: Option<DateRecord>,
    url: Option<String>,
    email: Option<String>,
    phone_number: Option<String>,
    #[serde(deserialize_with = "from_null")]
    people: Vec<User>,
    #[serde(deserialize_with = "from_null")]
    relation: Vec<User>,
    #[serde(deserialize_with = "from_null")]
    has_more: bool,
    formula: Option<Computed>,
    rollup: Option<Computed>,
    #[serde(deserialize_with = "from_null")]
    created_time: String,
    #[serde(deserialize_with = "from_null")]
    last_edited_time: String,
    created_by: Option<User>,
    last_edited_by: Option<User>,
    #[serde(deserialize_with = "from_null")]
    files: Vec<Named>,
    unique_id: Option<UniqueId>,
    verification: Option<Verification>,
}

impl PropertyRecord {
    pub(crate) fn output(self, may_nest: bool) -> PageProperty {
        let mut result = PageProperty {
            id: self.id,
            kind: self.kind,
            ..PageProperty::default()
        };
        result.plain_text = match result.kind.as_str() {
            "title" | "rich_text" => {
                result.text = plain_text(if result.kind == "title" {
                    self.title
                } else {
                    self.rich_text
                });
                result.text.clone()
            }
            "number" => {
                result.number = self.number;
                number(self.number)
            }
            "checkbox" => {
                result.checkbox = self.checkbox;
                self.checkbox
                    .map(|value| value.to_string())
                    .unwrap_or_default()
            }
            "select" | "status" => {
                let option = if result.kind == "select" {
                    self.select
                } else {
                    self.status
                };
                result.option = option.map(|value| value.name).unwrap_or_default();
                result.option.clone()
            }
            "multi_select" => {
                result.options = self
                    .multi_select
                    .into_iter()
                    .map(|value| value.name)
                    .collect();
                result.options.join(", ")
            }
            "date" => date_text(&mut result, self.date),
            "url" => {
                result.url = self.url.unwrap_or_default();
                result.url.clone()
            }
            "email" => {
                result.email = self.email.unwrap_or_default();
                result.email.clone()
            }
            "phone_number" => {
                result.phone_number = self.phone_number.unwrap_or_default();
                result.phone_number.clone()
            }
            "people" | "created_by" | "last_edited_by" => {
                let users = match result.kind.as_str() {
                    "created_by" => self.created_by.into_iter().collect(),
                    "last_edited_by" => self.last_edited_by.into_iter().collect(),
                    _ => self.people,
                };
                let mut labels = Vec::with_capacity(users.len());
                for user in users {
                    labels.push(if user.name.is_empty() {
                        user.id.clone()
                    } else {
                        user.name
                    });
                    result.user_ids.push(user.id);
                }
                labels.join(", ")
            }
            "relation" => {
                result.page_ids = self.relation.into_iter().map(|value| value.id).collect();
                result.truncated = self.has_more;
                result.page_ids.join(", ")
            }
            "formula" | "rollup" => {
                let computation = if result.kind == "formula" {
                    self.formula
                } else {
                    self.rollup
                };
                computed_text(&mut result, computation, may_nest)
            }
            "created_time" | "last_edited_time" => {
                let start = if result.kind == "created_time" {
                    self.created_time
                } else {
                    self.last_edited_time
                };
                result.date = Some(DateRange {
                    start: start.clone(),
                    ..DateRange::default()
                });
                start
            }
            "files" => self
                .files
                .into_iter()
                .map(|value| value.name)
                .collect::<Vec<_>>()
                .join(", "),
            "unique_id" => {
                if let Some(UniqueId {
                    prefix,
                    number: Some(number),
                }) = self.unique_id
                {
                    result.number = Some(number as f64);
                    result.text = match prefix.filter(|value| !value.is_empty()) {
                        Some(prefix) => format!("{prefix}-{number}"),
                        None => number.to_string(),
                    };
                }
                result.text.clone()
            }
            "verification" => self
                .verification
                .map(|value| value.state)
                .unwrap_or_default(),
            _ => String::new(),
        };
        result
    }
}

fn computed_text(
    result: &mut PageProperty,
    computation: Option<Computed>,
    may_nest: bool,
) -> String {
    let Some(value) = computation else {
        return String::new();
    };
    match value.kind.as_str() {
        "number" => {
            result.number = value.number;
            number(value.number)
        }
        "date" => date_text(result, value.date),
        "string" if result.kind == "formula" => {
            result.text = value.string.unwrap_or_default();
            result.text.clone()
        }
        "boolean" if result.kind == "formula" => {
            result.checkbox = value.boolean;
            value
                .boolean
                .map(|value| value.to_string())
                .unwrap_or_default()
        }
        "array" if may_nest && result.kind == "rollup" => {
            result.truncated = value.array.len() > 25;
            value
                .array
                .into_iter()
                .take(25)
                .map(|value| value.output(false).plain_text)
                .filter(|value| !value.is_empty())
                .collect::<Vec<_>>()
                .join(", ")
        }
        _ => String::new(),
    }
}

fn date_text(result: &mut PageProperty, date: Option<DateRecord>) -> String {
    let Some(date) = date.filter(|date| !date.start.is_empty()) else {
        return String::new();
    };
    let end = date.end.unwrap_or_default();
    let text = if end.is_empty() {
        date.start.clone()
    } else {
        format!("{}/{end}", date.start)
    };
    result.date = Some(DateRange {
        start: date.start,
        end,
        time_zone: date.time_zone.unwrap_or_default(),
    });
    text
}

fn number(value: Option<f64>) -> String {
    value.map(|value| value.to_string()).unwrap_or_default()
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Named {
    #[serde(deserialize_with = "from_null")]
    name: String,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct User {
    #[serde(deserialize_with = "from_null")]
    id: String,
    #[serde(deserialize_with = "from_null")]
    name: String,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct DateRecord {
    #[serde(deserialize_with = "from_null")]
    start: String,
    end: Option<String>,
    time_zone: Option<String>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Computed {
    #[serde(rename = "type", deserialize_with = "from_null")]
    kind: String,
    string: Option<String>,
    number: Option<f64>,
    boolean: Option<bool>,
    date: Option<DateRecord>,
    #[serde(deserialize_with = "from_null")]
    array: Vec<PropertyRecord>,
}

#[derive(Default, Deserialize)]
struct UniqueId {
    prefix: Option<String>,
    number: Option<i64>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Verification {
    #[serde(deserialize_with = "from_null")]
    state: String,
}
