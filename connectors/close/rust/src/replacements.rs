// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{models::*, responses::valid_id};
use serde_json::{Map, Value};

pub(super) fn lead(input: &UpdateLeadInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(&mut fields, "name", input.name.as_deref(), 255, false)?;
    text(
        &mut fields,
        "description",
        input.description.as_deref(),
        10000,
        true,
    )?;
    encode(fields)
}
pub(super) fn contact(input: &UpdateContactInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(&mut fields, "name", input.name.as_deref(), 1000, false)?;
    text(&mut fields, "title", input.title.as_deref(), 1000, true)?;
    encode(fields)
}
pub(super) fn opportunity(input: &UpdateOpportunityInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    if let Some(value) = input.value_cents {
        if value < 0 {
            return None;
        }
        fields.insert("value".to_owned(), Value::from(value));
    }
    identifier(
        &mut fields,
        "status_id",
        input.status_id.as_deref(),
        "stat_",
    )?;
    encode(fields)
}
pub(super) fn task(input: &UpdateTaskInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(&mut fields, "text", input.text.as_deref(), 10000, false)?;
    if let Some(value) = input.is_complete {
        fields.insert("is_complete".to_owned(), Value::from(value));
    }
    if let Some(value) = input.date.as_deref() {
        if !valid_date(value) {
            return None;
        }
        fields.insert("date".to_owned(), Value::from(value));
    }
    identifier(
        &mut fields,
        "assigned_to",
        input.assigned_to.as_deref(),
        "user_",
    )?;
    encode(fields)
}
pub(super) fn note(input: &UpdateNoteInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(&mut fields, "note", input.note.as_deref(), 100000, false)?;
    text(&mut fields, "title", input.title.as_deref(), 1000, true)?;
    if let Some(value) = input.pinned {
        fields.insert("pinned".to_owned(), Value::from(value));
    }
    encode(fields)
}
pub(super) fn call(input: &UpdateCallInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(&mut fields, "note", input.note.as_deref(), 100000, true)?;
    identifier(
        &mut fields,
        "outcome_id",
        input.outcome_id.as_deref(),
        "outcome_",
    )?;
    encode(fields)
}
pub(super) fn email(input: &UpdateEmailDraftInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(
        &mut fields,
        "subject",
        input.subject.as_deref(),
        1000,
        false,
    )?;
    text(
        &mut fields,
        "body_text",
        input.body_text.as_deref(),
        1048576,
        false,
    )?;
    encode(fields)
}
pub(super) fn sms(input: &UpdateSMSDraftInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(&mut fields, "text", Some(input.text.as_str()), 10000, false)?;
    encode(fields)
}
pub(super) fn meeting(input: &UpdateMeetingInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(
        &mut fields,
        "user_note_html",
        input.user_note_html.as_deref(),
        100000,
        true,
    )?;
    identifier(
        &mut fields,
        "outcome_id",
        input.outcome_id.as_deref(),
        "outcome_",
    )?;
    encode(fields)
}

pub(super) fn text(
    fields: &mut Map<String, Value>,
    key: &str,
    value: Option<&str>,
    maximum: usize,
    allow_blank: bool,
) -> Option<()> {
    if let Some(value) = value {
        if value.len() > maximum || (!allow_blank && value.trim().is_empty()) {
            return None;
        }
        fields.insert(key.to_owned(), Value::from(value));
    }
    Some(())
}
pub(super) fn identifier(
    fields: &mut Map<String, Value>,
    key: &str,
    value: Option<&str>,
    prefix: &str,
) -> Option<()> {
    if let Some(value) = value {
        if !valid_id(value, prefix) {
            return None;
        }
        fields.insert(key.to_owned(), Value::from(value));
    }
    Some(())
}
pub(super) fn valid_date(date: &str) -> bool {
    if date.is_empty() {
        return true;
    }
    let bytes = date.as_bytes();
    if bytes.len() != 10
        || bytes[4] != b'-'
        || bytes[7] != b'-'
        || !bytes
            .iter()
            .enumerate()
            .all(|(i, b)| i == 4 || i == 7 || b.is_ascii_digit())
    {
        return false;
    }
    let year = date[..4].parse::<u32>().expect("four date digits");
    let maximum = match &date[5..7] {
        "01" | "03" | "05" | "07" | "08" | "10" | "12" => 31,
        "04" | "06" | "09" | "11" => 30,
        "02" if year.is_multiple_of(400) || year.is_multiple_of(4) && !year.is_multiple_of(100) => {
            29
        }
        "02" => 28,
        _ => return false,
    };
    date[8..]
        .parse::<u32>()
        .is_ok_and(|day| (1..=maximum).contains(&day))
}
pub(super) fn encode(fields: Map<String, Value>) -> Option<Vec<u8>> {
    if fields.is_empty() {
        return None;
    }
    serde_json::to_vec(&fields).ok()
}
