// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{models::*, provider_fields::ProviderFields};
use serde::de::DeserializeOwned;

pub(super) fn valid_id(id: &str, prefix: &str) -> bool {
    id.starts_with(prefix)
        && id.len() <= 128
        && id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'-' | b'_'))
}
pub(super) fn detail_path(collection: &str, id: &str, prefix: &str) -> Option<String> {
    valid_id(id, prefix).then(|| format!("{collection}{id}/"))
}
pub(super) fn page_path(
    collection: &str,
    lead: Option<&str>,
    skip: i64,
    limit: i64,
    maximum: i64,
) -> Option<String> {
    if skip < 0 || !(0..=maximum).contains(&limit) {
        return None;
    }
    let limit = if limit == 0 { 100 } else { limit };
    match lead {
        None => Some(format!("{collection}?_skip={skip}&_limit={limit}")),
        Some(id) if valid_id(id, "lead_") => {
            let filter = if collection == "/task/" {
                "&_type=lead"
            } else {
                ""
            };
            Some(format!(
                "{collection}?_limit={limit}&_skip={skip}{filter}&lead_id={id}"
            ))
        }
        Some(_) => None,
    }
}
fn field<T: DeserializeOwned>(row: &ProviderFields, key: &str) -> Option<Option<T>> {
    row.0
        .get(key)
        .map(|v| serde_json::from_str(v.get()).ok())
        .unwrap_or(Some(None))
}
pub(super) fn record<T>(
    body: &[u8],
    decode: impl FnOnce(&ProviderFields) -> Option<T>,
) -> Option<T> {
    decode(&serde_json::from_str(&String::from_utf8_lossy(body)).ok()?)
}
pub(super) fn page<T, P>(
    body: &[u8],
    decode: impl Fn(&ProviderFields) -> Option<T>,
    page: impl FnOnce(Vec<T>, bool) -> P,
) -> Option<P> {
    record(body, |row| {
        let entries = field::<Vec<Option<ProviderFields>>>(row, "data")??;
        let rows = entries
            .into_iter()
            .map(|r| decode(&r.unwrap_or_default()))
            .collect::<Option<Vec<_>>>()?;
        Some(page(
            rows,
            field::<bool>(row, "has_more")?.unwrap_or_default(),
        ))
    })
}
pub(super) fn lead_detail(row: &ProviderFields) -> Option<Lead> {
    let record = lead(row)?;
    (!record.id.is_empty() && !record.name.is_empty()).then_some(record)
}
pub(super) fn lead(row: &ProviderFields) -> Option<Lead> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let name = field::<String>(row, "name")?.unwrap_or_default();
    Some(Lead { id, name })
}
pub(super) fn contact(row: &ProviderFields) -> Option<Contact> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let name = field::<String>(row, "name")?.unwrap_or_default();
    let display_name = field::<String>(row, "display_name")?.unwrap_or_default();
    let name = if name.is_empty() { display_name } else { name };
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    if !valid_id(&id, "cont_") || !valid_id(&lead_id, "lead_") {
        return None;
    }
    Some(Contact { id, name, lead_id })
}
pub(super) fn opportunity(row: &ProviderFields) -> Option<Opportunity> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    let value_cents = field::<i64>(row, "value")?;
    let status_id = field::<String>(row, "status_id")?.unwrap_or_default();
    if !valid_id(&id, "oppo_")
        || !valid_id(&lead_id, "lead_")
        || !valid_id(&status_id, "stat_")
        || value_cents.is_some_and(|n| n < 0)
    {
        return None;
    }
    Some(Opportunity {
        id,
        lead_id,
        value_cents,
        status_id,
    })
}
pub(super) fn task(row: &ProviderFields) -> Option<Task> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    let text = field::<String>(row, "text")?.unwrap_or_default();
    let is_complete = field::<bool>(row, "is_complete")?.unwrap_or_default();
    if !valid_id(&id, "task_") || !valid_id(&lead_id, "lead_") {
        return None;
    }
    Some(Task {
        id,
        lead_id,
        text,
        is_complete,
    })
}
pub(super) fn note(row: &ProviderFields) -> Option<Note> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    let note = field::<String>(row, "note")?.unwrap_or_default();
    let title = field::<String>(row, "title")?.unwrap_or_default();
    let pinned = field::<bool>(row, "pinned")?.unwrap_or_default();
    if !valid_id(&id, "acti_") || !valid_id(&lead_id, "lead_") {
        return None;
    }
    Some(Note {
        id,
        lead_id,
        note,
        title,
        pinned,
    })
}
pub(super) fn call_activity(row: &ProviderFields) -> Option<CallActivity> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    let direction = field::<String>(row, "direction")?.unwrap_or_default();
    let status = field::<String>(row, "status")?.unwrap_or_default();
    let duration_seconds = field::<i64>(row, "duration")?;
    let note = field::<String>(row, "note")?.unwrap_or_default();
    if !valid_id(&id, "acti_") || !valid_id(&lead_id, "lead_") {
        return None;
    }
    Some(CallActivity {
        id,
        lead_id,
        direction,
        status,
        duration_seconds,
        note,
    })
}
pub(super) fn email_activity(row: &ProviderFields) -> Option<EmailActivity> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    let status = field::<String>(row, "status")?.unwrap_or_default();
    let subject = field::<String>(row, "subject")?.unwrap_or_default();
    let body_text = field::<String>(row, "body_text")?.unwrap_or_default();
    let sender = field::<String>(row, "sender")?.unwrap_or_default();
    let to = field::<Vec<Option<String>>>(row, "to")?
        .unwrap_or_default()
        .into_iter()
        .map(Option::unwrap_or_default)
        .collect();
    if !valid_id(&id, "acti_") || !valid_id(&lead_id, "lead_") {
        return None;
    }
    Some(EmailActivity {
        id,
        lead_id,
        status,
        subject,
        body_text,
        sender,
        to,
    })
}
pub(super) fn sms_activity(row: &ProviderFields) -> Option<SMSActivity> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    let status = field::<String>(row, "status")?.unwrap_or_default();
    let text = field::<String>(row, "text")?.unwrap_or_default();
    let local_phone = field::<String>(row, "local_phone")?.unwrap_or_default();
    let remote_phone = field::<String>(row, "remote_phone")?.unwrap_or_default();
    if !valid_id(&id, "acti_") || !valid_id(&lead_id, "lead_") {
        return None;
    }
    Some(SMSActivity {
        id,
        lead_id,
        status,
        text,
        local_phone,
        remote_phone,
    })
}
pub(super) fn meeting_activity(row: &ProviderFields) -> Option<MeetingActivity> {
    let id = field::<String>(row, "id")?.unwrap_or_default();
    let lead_id = field::<String>(row, "lead_id")?.unwrap_or_default();
    let title = field::<String>(row, "title")?.unwrap_or_default();
    let status = field::<String>(row, "status")?.unwrap_or_default();
    let starts_at = field::<String>(row, "starts_at")?.unwrap_or_default();
    let ends_at = field::<String>(row, "ends_at")?.unwrap_or_default();
    let user_note_html = field::<String>(row, "user_note_html")?.unwrap_or_default();
    if !valid_id(&id, "acti_") || !valid_id(&lead_id, "lead_") {
        return None;
    }
    Some(MeetingActivity {
        id,
        lead_id,
        title,
        status,
        starts_at,
        ends_at,
        user_note_html,
    })
}
