// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    DateRange,
    filter::{valid_property, validate_date},
    records::parse_id,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, HashSet},
    net::IpAddr,
};

/// Notion's stable title property ID, independent of the column's name.
pub const TITLE_PROPERTY_ID: &str = "title";
type PropertyError = &'static str;

/// A whole Notion property value. Set the field indicated by the property type.
/// Empty values clear writable properties that allow it. Checkbox and status require a value.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PropertyValue {
    /// Notion property type, such as `title`, `number`, or `multi_select`.
    #[serde(rename = "type")]
    pub kind: String,
    /// Plain title or rich text, up to 20,000 Unicode characters.
    pub text: String,
    /// Finite numeric value, including zero.
    pub number: Option<f64>,
    /// Explicit checkbox state.
    pub checkbox: Option<bool>,
    /// Select option name or an existing status option name.
    pub option: String,
    /// Complete multi-select option list, up to 100 names.
    pub options: Vec<String>,
    /// Date, date-time or date range.
    pub date: Option<DateRange>,
    /// Absolute URL with a host.
    pub url: String,
    /// One plain email address.
    pub email: String,
    /// One line of phone text, up to 200 characters.
    pub phone_number: String,
    /// Complete people assignment, up to 100 Notion user IDs.
    pub user_ids: Vec<String>,
    /// Complete relation value, up to 100 Notion page IDs.
    pub page_ids: Vec<String>,
}

impl PropertyValue {
    /// Set the title to plain text.
    pub fn title(text: impl Into<String>) -> Self {
        Self {
            kind: "title".into(),
            text: text.into(),
            ..Self::default()
        }
    }

    /// Clear an optional property of the supplied Notion type.
    pub fn cleared(kind: impl Into<String>) -> Self {
        Self {
            kind: kind.into(),
            ..Self::default()
        }
    }
}

pub(crate) fn encode_properties(
    values: &BTreeMap<String, PropertyValue>,
) -> Result<Value, PropertyError> {
    if values.len() > 100 {
        return Err("Notion accepts at most 100 property values");
    }
    values
        .iter()
        .map(|(name, value)| {
            if !valid_property(name) || name.contains(['\r', '\n']) {
                return Err("Use property names or IDs without surrounding spaces or line breaks");
            }
            Ok((name.clone(), encode_property(value)?))
        })
        .collect::<Result<serde_json::Map<String, Value>, _>>()
        .map(Value::Object)
}

fn encode_property(value: &PropertyValue) -> Result<Value, PropertyError> {
    let kind = value.kind.as_str();
    let field = match kind {
        "title" | "rich_text" => "text",
        "select" | "status" => "option",
        "multi_select" => "options",
        "people" => "user_ids",
        "relation" => "page_ids",
        "number" | "checkbox" | "date" | "url" | "email" | "phone_number" => kind,
        _ => return Err("The Notion property type is missing or cannot be written"),
    };
    let has_foreign_field = [
        ("text", !value.text.is_empty()),
        ("number", value.number.is_some()),
        ("checkbox", value.checkbox.is_some()),
        ("option", !value.option.is_empty()),
        ("options", !value.options.is_empty()),
        ("date", value.date.is_some()),
        ("url", !value.url.is_empty()),
        ("email", !value.email.is_empty()),
        ("phone_number", !value.phone_number.is_empty()),
        ("user_ids", !value.user_ids.is_empty()),
        ("page_ids", !value.page_ids.is_empty()),
    ]
    .into_iter()
    .any(|(name, populated)| populated && name != field);
    if has_foreign_field {
        return Err("Use only the value field matching the Notion property type");
    }

    let encoded = match kind {
        "title" | "rich_text" => json!(encode_rich_text(&value.text, 20_000)?),
        "number" => match value.number {
            Some(number) if !number.is_finite() => return Err("Use a finite number"),
            number => json!(number),
        },
        "checkbox" => json!(value.checkbox.ok_or("A checkbox needs true or false")?),
        "select" if value.option.is_empty() => Value::Null,
        "select" | "status" => json!({"name": option_name(&value.option)?}),
        "multi_select" => json!(encode_options(&value.options)?),
        "date" => value
            .date
            .as_ref()
            .map(encode_date)
            .transpose()?
            .unwrap_or(Value::Null),
        "url" => nullable_text(
            &value.url,
            valid_url,
            "Use an absolute URL of at most 2,000 bytes",
        )?,
        "email" => nullable_text(
            &value.email,
            valid_email,
            "Use one plain email address of at most 200 bytes",
        )?,
        "phone_number" => nullable_text(
            &value.phone_number,
            valid_phone,
            "Use one line of phone text of at most 200 characters",
        )?,
        "people" => json!(encode_ids(
            &value.user_ids,
            |id| json!({"object": "user", "id": id})
        )?),
        "relation" => json!(encode_ids(&value.page_ids, |id| json!({"id": id}))?),
        _ => unreachable!("writable property types checked above"),
    };
    Ok(json!({kind: encoded}))
}

pub(crate) fn encode_rich_text(
    text: &str,
    maximum_characters: usize,
) -> Result<Vec<Value>, PropertyError> {
    if text.chars().count() > maximum_characters {
        return Err("Notion rich text exceeds the operation's character limit");
    }
    let mut chunks = Vec::new();
    let mut start = 0;
    let mut units = 0;
    for (index, character) in text.char_indices() {
        let width = character.len_utf16();
        if units + width > 2000 {
            chunks.push(&text[start..index]);
            start = index;
            units = 0;
        }
        units += width;
    }
    if start < text.len() {
        chunks.push(&text[start..]);
    }
    if chunks.len() > 100 {
        return Err("Notion accepts at most 100 rich text objects");
    }
    Ok(chunks
        .into_iter()
        .map(|content| json!({"type": "text", "text": {"content": content}}))
        .collect())
}

fn option_name(value: &str) -> Result<&str, PropertyError> {
    let value = value.trim();
    if value.is_empty() || value.chars().count() > 100 || value.contains([',', '\r', '\n']) {
        return Err("Use a one-line Notion option name of 1 to 100 characters without commas");
    }
    Ok(value)
}

fn encode_options(values: &[String]) -> Result<Vec<Value>, PropertyError> {
    if values.len() > 100 {
        return Err("Notion accepts at most 100 multi-select options");
    }
    let mut seen = HashSet::new();
    values
        .iter()
        .map(|value| {
            let name = option_name(value)?;
            if !seen.insert(name) {
                return Err("Notion multi-select options must be distinct");
            }
            Ok(json!({"name": name}))
        })
        .collect()
}

fn encode_date(value: &DateRange) -> Result<Value, PropertyError> {
    let start = validate_date(&value.start).ok_or("Use a YYYY-MM-DD or RFC 3339 date start")?;
    let mut encoded = json!({"start": start});
    if !value.end.trim().is_empty() {
        let end = validate_date(&value.end).ok_or("Use a YYYY-MM-DD or RFC 3339 date end")?;
        encoded["end"] = json!(end);
    }
    let zone = value.time_zone.trim();
    if !zone.is_empty() {
        let parts = zone.split('/');
        if zone.len() > 64
            || !zone.as_bytes()[0].is_ascii_alphabetic()
            || parts.clone().count() > 4
            || !parts.into_iter().all(|part| {
                !part.is_empty()
                    && part
                        .bytes()
                        .all(|byte| byte.is_ascii_alphanumeric() || b"_+-".contains(&byte))
            })
        {
            return Err("Use an IANA time zone name such as America/Los_Angeles");
        }
        encoded["time_zone"] = json!(zone);
    }
    Ok(encoded)
}

fn nullable_text(
    raw: &str,
    valid: fn(&str) -> bool,
    message: PropertyError,
) -> Result<Value, PropertyError> {
    if raw.is_empty() {
        return Ok(Value::Null);
    }
    let text = raw.trim();
    valid(text).then(|| json!(text)).ok_or(message)
}

fn valid_url(text: &str) -> bool {
    text.len() <= 2000
        && text
            .split_once("://")
            .is_some_and(|(_, rest)| !rest.is_empty() && !rest.starts_with(['/', '?', '#']))
        && url::Url::parse(text).is_ok_and(|url| url.has_host())
        && !text.bytes().any(|byte| byte.is_ascii_control())
}

fn valid_email(text: &str) -> bool {
    if text.len() > 200 {
        return false;
    }
    let Some((local, domain)) = text.split_once('@') else {
        return false;
    };
    let address_literal = domain
        .strip_prefix('[')
        .and_then(|domain| domain.strip_suffix(']'));
    is_dot_atom(local)
        && address_literal.map_or_else(
            || is_dot_atom(domain),
            |address| address.parse::<IpAddr>().is_ok(),
        )
}

fn is_dot_atom(text: &str) -> bool {
    text.split('.').all(|atom| {
        !atom.is_empty()
            && atom.chars().all(|character| {
                (character.is_ascii_graphic() || !character.is_ascii())
                    && !"()<>[]:;@\\,\"".contains(character)
            })
    })
}

fn valid_phone(text: &str) -> bool {
    text.chars().count() <= 200 && !text.contains(['\r', '\n'])
}

fn encode_ids(
    values: &[String],
    encode: impl Fn(String) -> Value,
) -> Result<Vec<Value>, PropertyError> {
    if values.len() > 100 {
        return Err("A Notion property accepts at most 100 IDs");
    }
    let mut seen = HashSet::new();
    let mut encoded = Vec::with_capacity(values.len());
    for value in values {
        let id = parse_id(value).ok_or("Use a Notion user or page ID")?;
        if seen.insert(id.clone()) {
            encoded.push(encode(id));
        }
    }
    Ok(encoded)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn encodes_every_writable_value_and_preserves_explicit_zero_and_false() {
        let id = "1f3c9a2e-5b7d-4e8a-9c01-23456789abcd";
        let values: BTreeMap<String, PropertyValue> = serde_json::from_value(json!({
            "Name": {"type": "title", "text": "Ada"},
            "Notes": {"type": "rich_text", "text": ""},
            "Points": {"type": "number", "number": 0},
            "Done": {"type": "checkbox", "checkbox": false},
            "Select": {"type": "select", "option": " New "},
            "Status": {"type": "status", "option": "Active"},
            "Tags": {"type": "multi_select", "options": ["First", "Second"]},
            "Due": {"type": "date", "date": {"start": "2028-02-29", "end": "2028-03-01", "timeZone": "UTC"}},
            "Link": {"type": "url", "url": " https://example.com/ "},
            "Email": {"type": "email", "email": "ada+notion@example.com"},
            "Phone": {"type": "phone_number", "phoneNumber": "+1 206 555 0100"},
            "Owners": {"type": "people", "userIds": [id, id.to_uppercase()]},
            "Tasks": {"type": "relation", "pageIds": [id]},
            "Cleared": {"type": "select"}
        })).unwrap();
        assert_eq!(
            encode_properties(&values).unwrap(),
            json!({
                "Name": {"title": [{"type": "text", "text": {"content": "Ada"}}]},
                "Notes": {"rich_text": []},
                "Points": {"number": 0.0},
                "Done": {"checkbox": false},
                "Select": {"select": {"name": "New"}},
                "Status": {"status": {"name": "Active"}},
                "Tags": {"multi_select": [{"name": "First"}, {"name": "Second"}]},
                "Due": {"date": {"start": "2028-02-29", "end": "2028-03-01", "time_zone": "UTC"}},
                "Link": {"url": "https://example.com/"},
                "Email": {"email": "ada+notion@example.com"},
                "Phone": {"phone_number": "+1 206 555 0100"},
                "Owners": {"people": [{"object": "user", "id": id}]},
                "Tasks": {"relation": [{"id": id}]},
                "Cleared": {"select": null}
            })
        );
    }

    #[test]
    fn rejects_inconsistent_or_invalid_values_without_echoing_them() {
        for input in [
            json!({"type": "checkbox"}),
            json!({"type": "status"}),
            json!({"type": "files"}),
            json!({"type": "number", "number": 1, "checkbox": false}),
            json!({"type": "multi_select", "options": ["one ", "one"]}),
            json!({"type": "select", "option": "one,two"}),
            json!({"type": "url", "url": "https:///example.com"}),
            json!({"type": "email", "email": "Ada <ada@example.com>"}),
            json!({"type": "email", "email": "a..b@example.com"}),
            json!({"type": "phone_number", "phoneNumber": "123\n456"}),
            json!({"type": "date", "date": {"start": "2027-02-29"}}),
            json!({"type": "date", "date": {"start": "2028-02-29", "timeZone": "Invalid zone"}}),
            json!({"type": "relation", "pageIds": ["unknown"]}),
        ] {
            let value = serde_json::from_value(input.clone()).unwrap();
            assert!(encode_property(&value).is_err(), "{input}");
        }
    }

    #[test]
    fn splits_rich_text_at_utf16_not_byte_boundaries() {
        let prefix = "a".repeat(1999);
        let text = format!("{prefix}💡b");
        let encoded = encode_rich_text(&text, 20_000).unwrap();
        assert_eq!(encoded.len(), 2);
        assert_eq!(encoded[0]["text"]["content"], prefix);
        assert_eq!(encoded[1]["text"]["content"], "💡b");
        assert!(encode_rich_text(&text, 2000).is_err());
    }
}
