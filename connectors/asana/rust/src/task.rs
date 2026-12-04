// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::Rfc3339NanoTimestamp;
use serde::de::DeserializeOwned;
use serde_json::{Value, json};

pub(super) const SUMMARY_FIELDS: &str = "name,resource_subtype,completed,completed_at,assignee.name,due_on,due_at,start_on,memberships.project.name,memberships.section.name,parent.name,permalink_url,created_at,modified_at";
const DETAIL_FIELDS: &str = "workspace.name,notes,custom_fields.name,custom_fields.resource_subtype,custom_fields.display_value,custom_fields.text_value,custom_fields.number_value,custom_fields.enum_value.name,custom_fields.multi_enum_values.name";

pub(super) fn detail_fields() -> String {
    format!("{SUMMARY_FIELDS},{DETAIL_FIELDS}")
}

pub(super) fn valid_gid(value: &str) -> bool {
    (1..=64).contains(&value.len()) && value.bytes().all(|byte| byte.is_ascii_digit())
}

pub(super) fn valid_assignee(value: &str) -> bool {
    value == "me" || valid_gid(value) || valid_email(value)
}

fn valid_email(email: &str) -> bool {
    let Some((local, domain)) = email.split_once('@') else {
        return false;
    };
    email.len() <= 254
        && !local.is_empty()
        && !domain.contains('@')
        && !email
            .bytes()
            .any(|c| matches!(c, b' ' | b'\t' | b'\n' | b'\r' | 0x0c))
        && domain
            .match_indices('.')
            .any(|(index, _)| index > 0 && index + 1 < domain.len())
}

pub(super) fn valid_offset(value: &str) -> bool {
    value.len() <= 4096 && value.bytes().all(|byte| (0x21..=0x7e).contains(&byte))
}

impl ProviderFields {
    pub(super) fn read<T: Default + DeserializeOwned>(&self, key: &str) -> Option<T> {
        match self.0.get(key).map(|value| value.get()) {
            None | Some("null") => Some(T::default()),
            Some(raw) => serde_json::from_str(raw).ok(),
        }
    }

    pub(super) fn reference<T>(
        &self,
        build: impl FnOnce(String, String) -> T,
    ) -> Option<Option<T>> {
        let id = self.read::<String>("gid")?;
        let name = self.read("name")?;
        Some(valid_gid(&id).then(|| build(id, name)))
    }
}

pub(super) fn task_detail(root: &ProviderFields) -> Option<Task> {
    task(&root.read("data")?, true)
}

pub(super) fn task_page(root: &ProviderFields) -> Option<ListTasksOutput> {
    let rows = root.read::<Option<Vec<ProviderFields>>>("data")??;
    if rows.len() > 100 {
        return None;
    }
    let tasks = rows
        .iter()
        .map(|row| task(row, false))
        .collect::<Option<_>>()?;
    let next_offset = root
        .read::<ProviderFields>("next_page")?
        .read::<String>("offset")?;
    valid_offset(&next_offset).then_some(ListTasksOutput { tasks, next_offset })
}

fn task(row: &ProviderFields, detail: bool) -> Option<Task> {
    let id = row.read::<String>("gid")?;
    if !valid_gid(&id) {
        return None;
    }
    let mut memberships = Vec::new();
    for member in row
        .read::<Vec<Option<ProviderFields>>>("memberships")?
        .into_iter()
        .flatten()
    {
        let project = member
            .read::<ProviderFields>("project")?
            .reference(|id, name| ProjectReference { id, name })?;
        let section = member
            .read::<ProviderFields>("section")?
            .reference(|id, name| SectionReference { id, name })?;
        if let Some(project) = project
            && memberships.len() < 20
        {
            memberships.push(TaskMembership { project, section });
        }
    }
    let mut custom_fields = Vec::new();
    for field in row
        .read::<Vec<Option<ProviderFields>>>("custom_fields")?
        .into_iter()
        .flatten()
    {
        if let Some(value) = custom_field(&field)?
            && detail
            && custom_fields.len() < 50
        {
            custom_fields.push(value);
        }
    }
    let workspace = row
        .read::<ProviderFields>("workspace")?
        .reference(|id, name| WorkspaceReference { id, name })?;
    let text = row.read::<String>("notes")?;
    let mut chars = text.chars();
    let notes = if detail {
        chars.by_ref().take(65536).collect()
    } else {
        String::new()
    };
    Some(Task {
        id,
        name: row.read("name")?,
        resource_subtype: row.read("resource_subtype")?,
        is_completed: row.read("completed")?,
        completed_at: timestamp(row, "completed_at")?,
        assignee: row
            .read::<ProviderFields>("assignee")?
            .reference(|id, name| UserReference { id, name })?,
        due_on: date(row, "due_on")?,
        due_at: timestamp(row, "due_at")?,
        start_on: date(row, "start_on")?,
        memberships,
        parent: row
            .read::<ProviderFields>("parent")?
            .reference(|id, name| TaskReference { id, name })?,
        workspace: workspace.filter(|_| detail),
        custom_fields,
        notes,
        is_notes_truncated: detail && chars.next().is_some(),
        permalink_url: row.read("permalink_url")?,
        created_at: timestamp(row, "created_at")?.unwrap_or_default(),
        modified_at: timestamp(row, "modified_at")?.unwrap_or_default(),
    })
}

fn custom_field(row: &ProviderFields) -> Option<Option<CustomFieldValue>> {
    let mut options = Vec::new();
    for option in row
        .read::<Vec<Option<ProviderFields>>>("multi_enum_values")?
        .into_iter()
        .flatten()
    {
        if let Some(option) = option.reference(|id, name| EnumOptionReference { id, name })? {
            options.push(option);
        }
    }
    let field = CustomFieldValue {
        id: row.read("gid")?,
        name: row.read("name")?,
        r#type: row.read("resource_subtype")?,
        display_value: row.read("display_value")?,
        text_value: row.read("text_value")?,
        number_value: row.read("number_value")?,
        enum_option: row
            .read::<ProviderFields>("enum_value")?
            .reference(|id, name| EnumOptionReference { id, name })?,
        multi_enum_options: options,
    };
    Some(valid_gid(&field.id).then_some(field))
}

fn timestamp(row: &ProviderFields, key: &str) -> Option<Option<Rfc3339NanoTimestamp>> {
    let value = row.read::<String>(key)?;
    if value.is_empty() {
        return Some(None);
    }
    Some(Some(Rfc3339NanoTimestamp::from_wire(&value).ok()?.to_utc()))
}

fn date(row: &ProviderFields, key: &str) -> Option<String> {
    let value = row.read::<String>(key)?;
    if !value.is_empty() {
        Rfc3339NanoTimestamp::from_wire(&format!("{value}T00:00:00Z")).ok()?;
    }
    Some(value)
}

pub(super) fn valid_text(text: &str) -> bool {
    text.chars().count() <= 65536
        && !text
            .chars()
            .any(|c| (c < ' ' && !matches!(c, '\n' | '\t' | '\r')) || c == '\x7f')
}
pub(super) fn custom_fields(
    fields: &[CustomFieldValueInput],
) -> Option<serde_json::Map<String, serde_json::Value>> {
    if fields.len() > 20 {
        return None;
    }
    let mut values = serde_json::Map::new();
    for field in fields {
        let id = field.custom_field_id.trim();
        if !valid_gid(id) || values.contains_key(id) {
            return None;
        }
        values.insert(id.to_owned(), custom_value(field)?);
    }
    Some(values)
}
fn custom_value(field: &CustomFieldValueInput) -> Option<Value> {
    match (
        &field.text,
        field.number,
        field.enum_option_id.trim(),
        &field.multi_enum_option_ids,
    ) {
        (Some(text), None, "", None) if valid_text(text) => Some(json!(text)),
        (None, Some(number), "", None) if number.is_finite() => Some(json!(number)),
        (None, None, id, None) if valid_gid(id) => Some(json!(id)),
        (None, None, "", Some(options)) if options.len() <= 50 => {
            let options = options.iter().map(|s| s.trim()).collect::<Vec<_>>();
            options
                .iter()
                .all(|id| valid_gid(id))
                .then(|| json!(options))
        }
        _ => None,
    }
}
