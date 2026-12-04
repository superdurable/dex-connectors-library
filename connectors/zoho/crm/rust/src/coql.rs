// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::models::{
    CoqlValue, FindRecordsInput, ListModifiedRecordsInput, RecordCondition, RecordSort,
};
use chrono::{DateTime, FixedOffset, NaiveDate, SecondsFormat, Timelike, Utc};
use dex_connectors_sdk::ValidationError;
use std::collections::HashSet;

pub(crate) const MODIFIED_TIME: &str = "Modified_Time";
pub(crate) const MAX_DEPTH: i32 = 100_000;

/// Build the COQL statement for a typed record search.
///
/// Rejects invalid selectors, literals, and page bounds before a provider request.
pub fn build_find_records_query(input: &FindRecordsInput) -> Result<String, ValidationError> {
    require_api_name(&input.module)?;
    validate_fields(&input.fields, 1, true)?;
    let limit = page_size(input.limit, 10)?;
    if input.offset < 0 || input.offset > MAX_DEPTH - limit {
        return Err(invalid("Invalid COQL offset"));
    }
    let where_clause = conditions(&input.conditions)?;
    let order = order_by(input.sort.as_ref())?;
    Ok(select(
        &input.module,
        &input.fields,
        &where_clause,
        &order,
        input.offset,
        limit,
    ))
}

/// Build the COQL statement for a page of records changed after a watermark.
///
/// Accepts a starting timestamp or a continuation cursor. Returned records are
/// ordered by modification time and record ID.
pub fn build_list_modified_records_query(
    input: &ListModifiedRecordsInput,
) -> Result<String, ValidationError> {
    require_api_name(&input.module)?;
    validate_fields(&input.fields, 1, true)?;
    let mut fields = input.fields.clone();
    if !fields.iter().any(|field| field == MODIFIED_TIME) {
        fields.push(MODIFIED_TIME.to_owned());
    }
    validate_fields(&fields, 1, true)?;
    let limit = page_size(input.limit, 100)?;
    let watermark = Watermark::from_input(input)?;
    Ok(select(
        &input.module,
        &fields,
        &watermark.condition(),
        "Modified_Time asc, id asc",
        0,
        limit,
    ))
}

pub(crate) fn require_api_name(value: &str) -> Result<(), ValidationError> {
    if !is_api_name(value) {
        return Err(invalid("Invalid Zoho CRM API name"));
    }
    Ok(())
}

pub(crate) fn is_api_name(value: &str) -> bool {
    let mut bytes = value.bytes();
    value.len() <= 100
        && bytes
            .next()
            .is_some_and(|first| first.is_ascii_alphabetic())
        && bytes.all(|byte| byte.is_ascii_alphanumeric() || byte == b'_')
}

pub(crate) fn is_field_path(value: &str) -> bool {
    let mut paths = value.split('.');
    (&mut paths).take(3).all(is_api_name) && paths.next().is_none()
}

pub(crate) fn is_record_id(value: &str) -> bool {
    (1..=20).contains(&value.len()) && value.bytes().all(|byte| byte.is_ascii_digit())
}

pub(crate) fn validate_fields(
    fields: &[String],
    minimum: usize,
    allow_lookup: bool,
) -> Result<(), ValidationError> {
    if !(minimum..=50).contains(&fields.len()) {
        return Err(invalid("Invalid number of Zoho CRM fields"));
    }
    let mut seen = HashSet::new();
    let accepted = if allow_lookup {
        is_field_path
    } else {
        is_api_name
    };
    for field in fields {
        if !accepted(field) || !seen.insert(field) {
            return Err(invalid("Invalid or duplicate Zoho CRM field"));
        }
    }
    Ok(())
}

pub(crate) fn page_size(value: i32, fallback: i32) -> Result<i32, ValidationError> {
    let limit = if value == 0 { fallback } else { value };
    if !(1..=200).contains(&limit) {
        return Err(invalid("Invalid Zoho CRM page size"));
    }
    Ok(limit)
}

pub(crate) fn parse_record_time(input: &str) -> Option<DateTime<FixedOffset>> {
    let text = input.as_bytes();
    if text.len() < 20
        || text.get(4) != Some(&b'-')
        || text.get(7) != Some(&b'-')
        || text.get(10) != Some(&b'T')
        || text.get(13) != Some(&b':')
        || text.get(16) != Some(&b':')
        || !date_shape(input.get(..10)?)
        || ![11, 12, 14, 15, 17, 18]
            .into_iter()
            .all(|index| text[index].is_ascii_digit())
        || text[17] > b'5'
    {
        return None;
    }
    let mut tail = &text[19..];
    if matches!(tail.first(), Some(b'.' | b',')) {
        let digits = tail[1..]
            .iter()
            .take_while(|byte| byte.is_ascii_digit())
            .count();
        if digits == 0 {
            return None;
        }
        tail = &tail[1 + digits..];
    }
    if tail != b"Z"
        && !(tail.len() == 6
            && matches!(tail[0], b'+' | b'-')
            && tail[3] == b':'
            && [1, 2, 4, 5]
                .into_iter()
                .all(|index| tail[index].is_ascii_digit()))
    {
        return None;
    }
    let adjusted = input.replace(',', ".");
    DateTime::parse_from_rfc3339(&adjusted).ok()
}

#[derive(Clone, Copy)]
pub(crate) struct Watermark {
    timestamp: DateTime<Utc>,
    record_id: u128,
}

impl Watermark {
    pub(crate) fn from_input(input: &ListModifiedRecordsInput) -> Result<Self, ValidationError> {
        match (input.cursor.is_empty(), input.modified_since.is_empty()) {
            (true, false) => Self::parse(&input.modified_since, "0"),
            (false, true) => {
                let (timestamp, id) = input
                    .cursor
                    .split_once('/')
                    .ok_or_else(|| invalid("Invalid record cursor"))?;
                if timestamp.len() != 20 || !timestamp.ends_with('Z') {
                    return Err(invalid("Invalid record cursor"));
                }
                Self::parse(timestamp, id)
            }
            _ => Err(invalid("Supply one Zoho CRM timestamp or cursor")),
        }
    }

    pub(crate) fn advance(self, time: &str, id: &str) -> Result<Self, ValidationError> {
        let next = Self::parse(time, id)?;
        if next.timestamp < self.timestamp
            || (next.timestamp == self.timestamp
                && self.record_id != 0
                && next.record_id <= self.record_id)
        {
            return Err(invalid("Zoho CRM records are out of order"));
        }
        Ok(next)
    }

    pub(crate) fn cursor(self) -> String {
        format!(
            "{}/{}",
            self.timestamp.to_rfc3339_opts(SecondsFormat::Secs, true),
            self.record_id
        )
    }

    fn condition(self) -> String {
        let time = self.timestamp.to_rfc3339_opts(SecondsFormat::Secs, false);
        if self.record_id == 0 {
            format!("Modified_Time >= '{time}'")
        } else {
            format!(
                "(Modified_Time > '{time}' or (Modified_Time = '{time}' and id > {}))",
                self.record_id
            )
        }
    }

    fn parse(time: &str, id: &str) -> Result<Self, ValidationError> {
        if !is_record_id(id) {
            return Err(invalid("Invalid Zoho CRM record ID"));
        }
        let timestamp = parse_record_time(time)
            .and_then(|value| value.with_nanosecond(0))
            .ok_or_else(|| invalid("Invalid Zoho CRM timestamp"))?
            .with_timezone(&Utc);
        let record_id = id
            .parse()
            .map_err(|_| invalid("Invalid Zoho CRM record ID"))?;
        Ok(Self {
            timestamp,
            record_id,
        })
    }
}

fn conditions(conditions: &[RecordCondition]) -> Result<String, ValidationError> {
    let (first, rest) = conditions
        .split_first()
        .ok_or_else(|| invalid("Missing COQL conditions"))?;
    if conditions.len() > 10 {
        return Err(invalid("Too many COQL conditions"));
    }
    let mut expression = condition(first)?;
    for item in rest {
        expression = format!("({expression} and {})", condition(item)?);
    }
    Ok(expression)
}

fn condition(condition: &RecordCondition) -> Result<String, ValidationError> {
    if !is_field_path(&condition.field) {
        return Err(invalid("Invalid COQL condition field"));
    }
    let operator = condition.operator.as_str();
    let prefix = format!("{} {operator}", condition.field);
    let value = condition.value.as_ref();
    let is_list = |value: &CoqlValue| matches!(value.kind.as_str(), "textList" | "recordIdList");
    let literal = match operator {
        "is null" | "is not null" if value.is_none() => return Ok(prefix),
        "in" | "not in" => value.filter(|item| is_list(item)),
        "=" | "!=" => value.filter(|item| !is_list(item)),
        ">" | ">=" | "<" | "<=" => {
            value.filter(|item| matches!(item.kind.as_str(), "number" | "date" | "dateTime"))
        }
        _ => None,
    }
    .ok_or_else(|| invalid("Invalid COQL operator and value pairing"))?;
    Ok(format!("{prefix} {}", render_literal(literal)?))
}

fn render_literal(value: &CoqlValue) -> Result<String, ValidationError> {
    let text = value.text.as_str();
    match value.kind.as_str() {
        "text" => quote(text),
        "number" if is_decimal(text) => Ok(text.to_owned()),
        "boolean" => Ok(value.boolean_value.to_string()),
        "date" if date_shape(text) && NaiveDate::parse_from_str(text, "%Y-%m-%d").is_ok() => {
            quote(text)
        }
        "dateTime" if !text.ends_with('Z') && parse_record_time(text).is_some() => quote(text),
        "recordId" if is_record_id(text) => quote(text),
        "textList" | "recordIdList" if (1..=100).contains(&value.texts.len()) => {
            let values = value
                .texts
                .iter()
                .map(|text| {
                    if value.kind == "recordIdList" && !is_record_id(text) {
                        return Err(invalid("Invalid COQL record ID"));
                    }
                    quote(text)
                })
                .collect::<Result<Vec<_>, _>>()?;
            Ok(format!("({})", values.join(", ")))
        }
        _ => Err(invalid("Invalid COQL value")),
    }
}

fn date_shape(text: &str) -> bool {
    text.len() == 10
        && text.bytes().enumerate().all(|(index, byte)| match index {
            4 | 7 => byte == b'-',
            _ => byte.is_ascii_digit(),
        })
}

fn is_decimal(value: &str) -> bool {
    let unsigned = value.strip_prefix('-').unwrap_or(value);
    let (whole, fraction) = unsigned
        .split_once('.')
        .map_or((unsigned, None), |(whole, fraction)| {
            (whole, Some(fraction))
        });
    (1..=18).contains(&whole.len())
        && whole.bytes().all(|byte| byte.is_ascii_digit())
        && fraction.is_none_or(|part| {
            (1..=9).contains(&part.len()) && part.bytes().all(|byte| byte.is_ascii_digit())
        })
}

fn quote(value: &str) -> Result<String, ValidationError> {
    if !(1..=1_000).contains(&value.chars().count())
        || value
            .chars()
            .any(|character| character == '\'' || character == '\\' || character.is_control())
    {
        return Err(invalid("Invalid COQL quoted value"));
    }
    Ok(format!("'{value}'"))
}

fn order_by(sort: Option<&RecordSort>) -> Result<String, ValidationError> {
    let Some(sort) = sort else {
        return Ok("id asc".into());
    };
    if !is_field_path(&sort.field) {
        return Err(invalid("Invalid COQL sort field"));
    }
    let direction = if sort.is_descending { "desc" } else { "asc" };
    if sort.field == "id" {
        Ok(format!("id {direction}"))
    } else {
        Ok(format!("{} {direction}, id asc", sort.field))
    }
}

fn select(
    module: &str,
    fields: &[String],
    where_clause: &str,
    order: &str,
    offset: i32,
    limit: i32,
) -> String {
    let selected = fields
        .iter()
        .map(String::as_str)
        .filter(|field| *field != "id")
        .collect::<Vec<_>>()
        .join(", ");
    let selected = if selected.is_empty() { "id" } else { &selected };
    format!(
        "select {selected} from {module} where {where_clause} order by {order} limit {offset}, {limit}"
    )
}

fn invalid(message: &'static str) -> ValidationError {
    ValidationError::new(message)
}
