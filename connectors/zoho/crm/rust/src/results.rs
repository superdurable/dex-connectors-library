// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    coql::{
        MAX_DEPTH, MODIFIED_TIME, Watermark, is_api_name, is_field_path, is_record_id, page_size,
    },
    models::*,
};
use serde::Deserialize;
use serde_json::Value;

pub(crate) fn find(input: &FindRecordsInput, body: &[u8]) -> Option<FindRecordsOutput> {
    let (records, has_more) = records(&input.module, body)?;
    let count = i32::try_from(records.len()).ok()?;
    if count > page_size(input.limit, 10).ok()? {
        return None;
    }
    let following = input.offset.checked_add(count)?;
    let next_offset = if has_more && count != 0 && following < MAX_DEPTH {
        following
    } else {
        0
    };
    Some(FindRecordsOutput {
        module: input.module.clone(),
        records,
        next_offset,
    })
}

pub(crate) fn modified(
    input: &ListModifiedRecordsInput,
    body: &[u8],
) -> Option<ListModifiedRecordsOutput> {
    let (records, has_more) = records(&input.module, body)?;
    if i32::try_from(records.len()).ok()? > page_size(input.limit, 100).ok()? {
        return None;
    }
    let mut watermark = Watermark::from_input(input).ok()?;
    for record in &records {
        let time = record.fields.get(MODIFIED_TIME)?.as_str()?;
        watermark = watermark.advance(time, &record.id).ok()?;
    }
    Some(ListModifiedRecordsOutput {
        module: input.module.clone(),
        has_more: has_more && !records.is_empty(),
        records,
        cursor: watermark.cursor(),
    })
}

pub(crate) fn get(input: &GetRecordInput, body: &[u8]) -> Option<Option<ZohoRecord>> {
    let (mut records, _) = records(&input.module, body)?;
    match records.len() {
        0 => Some(None),
        1 if records[0].id == input.record_id => Some(records.pop()),
        _ => None,
    }
}

pub(crate) fn fields(input: &ListModuleFieldsInput, body: &[u8]) -> Option<ListModuleFieldsOutput> {
    let envelope: FieldsEnvelope = serde_json::from_slice(body).ok()?;
    let fields = envelope
        .fields
        .into_iter()
        .map(FieldWire::into_field)
        .collect::<Option<Vec<_>>>()?;
    Some(ListModuleFieldsOutput {
        module: input.module.clone(),
        fields,
    })
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct RecordPage {
    data: Option<Vec<Value>>,
    info: Option<RecordInfo>,
}

#[derive(Deserialize)]
struct RecordInfo {
    more_records: Option<bool>,
}

fn records(module: &str, body: &[u8]) -> Option<(Vec<ZohoRecord>, bool)> {
    if body.iter().all(u8::is_ascii_whitespace) {
        return Some((Vec::new(), false));
    }
    let page: Option<RecordPage> = serde_json::from_slice(body).ok()?;
    let page = page.unwrap_or_default();
    let has_more = page
        .info
        .and_then(|info| info.more_records)
        .unwrap_or_default();
    let records = page
        .data
        .unwrap_or_default()
        .into_iter()
        .map(|row| record(module, row))
        .collect::<Option<Vec<_>>>()?;
    Some((records, has_more))
}

fn record(module: &str, value: Value) -> Option<ZohoRecord> {
    let Value::Object(mut values) = value else {
        return None;
    };
    let Value::String(id) = values.remove("id")? else {
        return None;
    };
    if !is_record_id(&id) {
        return None;
    }
    let fields = values
        .into_iter()
        .filter(|(name, _)| is_field_path(name))
        .collect();
    Some(ZohoRecord {
        module: module.to_owned(),
        id,
        fields,
    })
}

#[derive(Deserialize)]
struct FieldsEnvelope {
    fields: Vec<FieldWire>,
}

#[derive(Deserialize)]
struct FieldWire {
    api_name: String,
    display_label: Option<String>,
    data_type: String,
    custom_field: Option<bool>,
    read_only: Option<bool>,
    system_mandatory: Option<bool>,
    unique: Option<Value>,
    length: Option<i64>,
    lookup: Option<Lookup>,
    pick_list_values: Option<Vec<Option<PicklistWire>>>,
}

#[derive(Deserialize)]
struct Lookup {
    module: Option<LookupModule>,
}

#[derive(Deserialize)]
struct LookupModule {
    api_name: Option<String>,
}

#[derive(Default, Deserialize)]
struct PicklistWire {
    actual_value: Option<String>,
    display_value: Option<String>,
    #[serde(rename = "type")]
    status: Option<String>,
}

impl FieldWire {
    fn into_field(self) -> Option<ModuleField> {
        if !is_api_name(&self.api_name) || self.data_type.is_empty() {
            return None;
        }
        let lookup_module = self
            .lookup
            .and_then(|lookup| lookup.module)
            .and_then(|module| module.api_name)
            .filter(|name| is_api_name(name))
            .unwrap_or_default();
        let picklist_values = self
            .pick_list_values
            .unwrap_or_default()
            .into_iter()
            .map(|option| {
                let option = option.unwrap_or_default();
                PicklistValue {
                    actual_value: option.actual_value.unwrap_or_default(),
                    display_value: option.display_value.unwrap_or_default(),
                    is_unused: option.status.as_deref() == Some("unused"),
                }
            })
            .collect();
        Some(ModuleField {
            api_name: self.api_name,
            display_label: self.display_label.unwrap_or_default(),
            data_type: self.data_type,
            is_custom: self.custom_field.unwrap_or_default(),
            is_read_only: self.read_only.unwrap_or_default(),
            is_system_mandatory: self.system_mandatory.unwrap_or_default(),
            is_unique: self.unique.is_some_and(|unique| {
                unique
                    .as_object()
                    .is_some_and(|details| !details.is_empty())
            }),
            length: self.length.unwrap_or_default().max(0),
            lookup_module,
            picklist_values,
        })
    }
}
