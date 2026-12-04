// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    models::*,
    replacements::{encode, identifier, text, valid_date},
    responses::valid_id,
};
use serde_json::{Map, Value};
use std::net::IpAddr;

pub(super) fn create_lead(input: &CreateLeadInput) -> Option<Vec<u8>> {
    let mut fields = Map::new();
    text(&mut fields, "name", Some(&input.name), 255, false)?;
    text(
        &mut fields,
        "description",
        optional(&input.description),
        10000,
        true,
    )?;
    encode(fields)
}
pub(super) fn create_contact(input: &CreateContactInput) -> Option<Vec<u8>> {
    let mut fields = parent(&input.lead_id)?;
    text(&mut fields, "name", Some(&input.name), 1000, false)?;
    text(&mut fields, "title", optional(&input.title), 1000, true)?;
    encode(fields)
}
pub(super) fn create_opportunity(input: &CreateOpportunityInput) -> Option<Vec<u8>> {
    let mut fields = parent(&input.lead_id)?;
    if let Some(cents) = input.value_cents {
        if cents < 0 {
            return None;
        }
        fields.insert("value".into(), cents.into());
    }
    identifier(
        &mut fields,
        "status_id",
        optional(&input.status_id),
        "stat_",
    )?;
    if let Some(period) = optional(&input.value_period) {
        if !matches!(period, "one_time" | "monthly" | "annual") {
            return None;
        }
        fields.insert("value_period".into(), period.into());
    }
    encode(fields)
}
pub(super) fn create_task(input: &CreateTaskInput) -> Option<Vec<u8>> {
    let mut fields = parent(&input.lead_id)?;
    fields.insert("_type".into(), "lead".into());
    text(&mut fields, "text", Some(&input.text), 10000, false)?;
    identifier(
        &mut fields,
        "assigned_to",
        optional(&input.assigned_to),
        "user_",
    )?;
    if let Some(date) = optional(&input.date) {
        if !valid_date(date) {
            return None;
        }
        fields.insert("date".into(), date.into());
    }
    encode(fields)
}
pub(super) fn create_note(input: &CreateNoteInput) -> Option<Vec<u8>> {
    let mut fields = parent(&input.lead_id)?;
    text(&mut fields, "note", Some(&input.note), 100000, false)?;
    text(&mut fields, "title", optional(&input.title), 1000, true)?;
    if input.pinned == Some(true) {
        fields.insert("pinned".into(), true.into());
    }
    encode(fields)
}
pub(super) fn log_call(input: &LogCallInput) -> Option<Vec<u8>> {
    if !matches!(input.direction.as_str(), "inbound" | "outbound")
        || !(0..=604800).contains(&input.duration_seconds)
    {
        return None;
    }
    let mut fields = parent(&input.lead_id)?;
    fields.insert("direction".into(), input.direction.as_str().into());
    fields.insert("duration".into(), input.duration_seconds.into());
    if let Some(number) = optional(&input.phone) {
        fields.insert("phone".into(), phone(number)?.into());
    }
    text(&mut fields, "note", optional(&input.note), 100000, true)?;
    encode(fields)
}
pub(super) fn create_sms(input: &CreateSMSInput) -> Option<Vec<u8>> {
    let mut fields = message(&input.lead_id, &input.status)?;
    fields.insert("local_phone".into(), phone(&input.local_phone)?.into());
    fields.insert("remote_phone".into(), phone(&input.remote_phone)?.into());
    text(&mut fields, "text", Some(&input.text), 10000, false)?;
    encode(fields)
}
pub(super) fn create_email(input: &CreateEmailInput) -> Option<Vec<u8>> {
    let mut fields = message(&input.lead_id, &input.status)?;
    if !(1..=50).contains(&input.to.len()) || !input.to.iter().all(|address| valid_address(address))
    {
        return None;
    }
    let sender = optional(&input.sender);
    if let Some(sender) = sender {
        if !valid_address(sender) {
            return None;
        }
        fields.insert("sender".into(), sender.into());
    } else if input.status == "outbox" {
        return None;
    }
    fields.insert("to".into(), serde_json::to_value(&input.to).ok()?);
    text(&mut fields, "subject", Some(&input.subject), 1000, false)?;
    text(
        &mut fields,
        "body_text",
        Some(&input.body_text),
        1048576,
        false,
    )?;
    encode(fields)
}
fn parent(lead: &str) -> Option<Map<String, Value>> {
    valid_id(lead, "lead_").then(|| Map::from_iter([("lead_id".into(), lead.into())]))
}
fn message(lead: &str, status: &str) -> Option<Map<String, Value>> {
    if !matches!(status, "draft" | "outbox") {
        return None;
    }
    let mut fields = parent(lead)?;
    fields.insert("status".into(), status.into());
    Some(fields)
}
fn optional(value: &Option<String>) -> Option<&str> {
    value.as_deref().filter(|value| !value.is_empty())
}
fn phone(value: &str) -> Option<&str> {
    let digits = value.strip_prefix('+')?;
    ((2..=15).contains(&digits.len())
        && !digits.starts_with('0')
        && digits.bytes().all(|b| b.is_ascii_digit()))
    .then_some(value)
}
fn valid_address(value: &str) -> bool {
    if value.len() > 320 {
        return false;
    }
    let Some((local, domain)) = value.split_once('@') else {
        return false;
    };
    if !mailbox_atom(local) {
        return false;
    }
    if let Some(literal) = domain.strip_prefix('[').and_then(|d| d.strip_suffix(']')) {
        literal.parse::<IpAddr>().is_ok()
    } else {
        mailbox_atom(domain)
    }
}
fn mailbox_atom(value: &str) -> bool {
    !value.is_empty()
        && !value.starts_with('.')
        && !value.ends_with('.')
        && !value.contains("..")
        && !value
            .chars()
            .any(|c| c <= ' ' || c == '\u{7f}' || r#"()<>[]:;@\,""#.contains(c))
}
