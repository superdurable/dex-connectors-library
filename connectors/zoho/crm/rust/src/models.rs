// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::BTreeMap;

/// Typed value in a COQL condition.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CoqlValue {
    /// Value kind such as text, textList, number, boolean, date, dateTime, recordId, or recordIdList.
    pub kind: String,
    /// Scalar text or the decimal or time literal.
    pub text: String,
    /// Entries of a text or record ID list.
    pub texts: Vec<String>,
    /// Checkbox value used by the boolean kind.
    #[serde(rename = "boolean", skip_serializing_if = "is_false")]
    pub boolean_value: bool,
}

/// One typed COQL condition.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RecordCondition {
    /// Field API name or lookup path with at most two joins.
    pub field: String,
    /// COQL comparator such as =, in, or is null.
    pub operator: String,
    /// Value to compare, or null for is null and is not null.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub value: Option<CoqlValue>,
}

/// Sort order for COQL results.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RecordSort {
    /// Field API name or lookup path used for sorting.
    pub field: String,
    /// True to order the chosen field in descending order.
    pub is_descending: bool,
}

/// Find records matching all conditions in one Zoho CRM module.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FindRecordsInput {
    /// Module API name.
    pub module: String,
    /// One to 50 field API names or lookup paths.
    pub fields: Vec<String>,
    /// One to ten search conditions.
    pub conditions: Vec<RecordCondition>,
    /// Optional explicit sort. Null sorts by ID.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub sort: Option<RecordSort>,
    /// Page size from 1 to 200, or zero for 10.
    pub limit: i32,
    /// Number of matching records to skip.
    pub offset: i32,
}

/// An ordered page of search results.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FindRecordsOutput {
    /// Module API name.
    pub module: String,
    /// Results in the requested order.
    pub records: Vec<ZohoRecord>,
    /// Offset for the following page, or zero on the last page.
    #[serde(skip_serializing_if = "is_zero_i32")]
    pub next_offset: i32,
}

/// Read a page of changed records after a timestamp or prior cursor.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListModifiedRecordsInput {
    /// Module API name.
    pub module: String,
    /// Field API names or lookup paths. Modified_Time is always selected.
    pub fields: Vec<String>,
    /// RFC 3339 date and time from which to start. Blank when a cursor is supplied.
    pub modified_since: String,
    /// Cursor returned by the previous page. Blank when a timestamp is supplied.
    pub cursor: String,
    /// Page size from 1 to 200, or zero for 100.
    pub limit: i32,
}

/// An ordered page of changes and its next cursor.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListModifiedRecordsOutput {
    /// Module API name.
    pub module: String,
    /// Records ordered by modification time and ID.
    pub records: Vec<ZohoRecord>,
    /// Whether the provider reports more records after this page.
    #[serde(skip_serializing_if = "is_false")]
    pub has_more: bool,
    /// Watermark after the last record or the starting cursor on an empty page.
    pub cursor: String,
}

/// Read one record by ID from a Zoho CRM module.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetRecordInput {
    /// Module API name.
    pub module: String,
    /// Numeric record ID.
    pub record_id: String,
    /// Field API names, or an empty list to return every field.
    pub fields: Vec<String>,
}

/// Read field metadata for one Zoho CRM module.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListModuleFieldsInput {
    /// Module API name.
    pub module: String,
}

/// Field information in the provider’s original order.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListModuleFieldsOutput {
    /// Module API name.
    pub module: String,
    /// Field metadata in provider order.
    pub fields: Vec<ModuleField>,
}

/// One Zoho CRM record with fields in their provider JSON types.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ZohoRecord {
    /// Module API name.
    pub module: String,
    /// Numeric record ID.
    pub id: String,
    /// Record fields by Zoho CRM API name.
    pub fields: BTreeMap<String, Value>,
}

/// Metadata for one field in a Zoho CRM module.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ModuleField {
    /// Name used in Zoho CRM API calls.
    pub api_name: String,
    /// Original display label.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub display_label: String,
    /// Provider field type.
    pub data_type: String,
    /// Whether the field was created by the organization.
    #[serde(skip_serializing_if = "is_false")]
    pub is_custom: bool,
    /// Whether the connected user can only read the field.
    #[serde(skip_serializing_if = "is_false")]
    pub is_read_only: bool,
    /// Whether all new records require the field.
    #[serde(skip_serializing_if = "is_false")]
    pub is_system_mandatory: bool,
    /// Whether the field forbids duplicate values.
    #[serde(skip_serializing_if = "is_false")]
    pub is_unique: bool,
    /// Maximum field length, or zero when the provider omits it.
    #[serde(skip_serializing_if = "is_zero_i64")]
    pub length: i64,
    /// Module targeted by a lookup field.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub lookup_module: String,
    /// Picklist options in provider order.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub picklist_values: Vec<PicklistValue>,
}

/// One option of a picklist or multi-select picklist.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PicklistValue {
    /// Value stored by the record.
    pub actual_value: String,
    /// Original display label.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub display_value: String,
    /// Whether the option is retained but unavailable for new selections.
    #[serde(skip_serializing_if = "is_false")]
    pub is_unused: bool,
}

fn is_false(value: &bool) -> bool {
    !*value
}

fn is_zero_i32(value: &i32) -> bool {
    *value == 0
}

fn is_zero_i64(value: &i64) -> bool {
    *value == 0
}
