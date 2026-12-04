// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Record, generated_definitions,
    get_record::decode_provider_record,
    provider_fields::ProviderFields,
    record_exchange::{escape_segment, valid_id, valid_identifier},
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{collections::HashSet, sync::Arc};

/// Match a field against exactly one text, numeric or checkbox value.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct FieldEqualityFilter {
    /// Field name or ID, without braces or backslashes.
    pub field: String,
    /// Text literal. Quotes are escaped for Airtable's formula syntax.
    pub text: Option<String>,
    /// Finite numeric literal.
    pub number: Option<f64>,
    /// Checked or unchecked field.
    pub checkbox: Option<bool>,
}

impl FieldEqualityFilter {
    fn condition(&self) -> Option<String> {
        if !valid_identifier(&self.field) || self.field.contains(['{', '}', '\\']) {
            return None;
        }
        let field = format!("{{{}}}", self.field);
        match (&self.text, self.number, self.checkbox) {
            (Some(text), None, None)
                if !text.contains('\\') && !text.chars().any(char::is_control) =>
            {
                Some(format!("{field} = \"{}\"", text.replace('"', "\\\"")))
            }
            (None, Some(number), None) if number.is_finite() => Some(format!("{field} = {number}")),
            (None, None, Some(true)) => Some(format!("{field} = TRUE()")),
            (None, None, Some(false)) => Some(format!("NOT({field})")),
            _ => None,
        }
    }
}

/// Sort a page by a field, optionally specifying asc or desc.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct RecordSort {
    /// Name or ID of the field to sort.
    pub field: String,
    /// Empty selects Airtable's ascending default.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub direction: String,
}

/// Select one page from an Airtable table.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListRecordsInput {
    /// Stable base ID.
    pub base_id: String,
    /// Stable table ID or literal name.
    pub table_id_or_name: String,
    /// Up to 25 field equality conditions, combined with AND.
    pub filters: Vec<FieldEqualityFilter>,
    /// Optional raw formula supplied by the application.
    pub formula: String,
    /// Requested field names or IDs, in order.
    pub fields: Vec<String>,
    /// Ordered field sort specifications.
    pub sort: Vec<RecordSort>,
    /// Restrict the page to this view.
    pub view_id_or_name: String,
    /// Page size from one to 100. Zero requests 100.
    pub page_size: i32,
    /// Opaque continuation from the preceding page.
    pub offset: String,
}

impl ListRecordsInput {
    fn request(&self) -> Option<(Value, String, usize)> {
        if !valid_id(&self.base_id, "app")
            || !valid_identifier(&self.table_id_or_name)
            || !(0..=100).contains(&self.page_size)
            || self.offset.len() > 1024
            || self.filters.len() > 25
            || self.formula.len() > 16000
            || self.fields.len() > 500
            || self.sort.len() > 10
            || self.fields.iter().any(|field| !valid_identifier(field))
            || self.sort.iter().any(|sort| {
                !valid_identifier(&sort.field)
                    || !matches!(sort.direction.as_str(), "" | "asc" | "desc")
            })
            || (!self.view_id_or_name.is_empty() && !valid_identifier(&self.view_id_or_name))
        {
            return None;
        }
        let mut conditions = self
            .filters
            .iter()
            .map(FieldEqualityFilter::condition)
            .collect::<Option<Vec<_>>>()?;
        if !self.formula.trim().is_empty() {
            conditions.push(format!("({})", self.formula));
        }
        let formula = if conditions.len() > 1 {
            format!("AND({})", conditions.join(", "))
        } else {
            conditions.pop().unwrap_or_default()
        };
        if formula.len() > 16000 {
            return None;
        }
        let size = if self.page_size == 0 {
            100
        } else {
            self.page_size as usize
        };
        let mut body = json!({"pageSize":size});
        if !formula.is_empty() {
            body["filterByFormula"] = json!(formula);
        }
        if !self.offset.is_empty() {
            body["offset"] = json!(self.offset);
        }
        if !self.view_id_or_name.is_empty() {
            body["view"] = json!(self.view_id_or_name);
        }
        if !self.sort.is_empty() {
            body["sort"] = json!(self.sort);
        }
        if !self.fields.is_empty() {
            let mut seen = HashSet::new();
            body["fields"] = json!(
                self.fields
                    .iter()
                    .filter(|field| seen.insert(*field))
                    .collect::<Vec<_>>()
            );
        }
        Some((body, formula, size))
    }
}

/// One bounded page and the opaque cursor to its successor.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct RecordPage {
    /// Records in provider order.
    pub records: Vec<Record>,
    /// Empty on the final page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub offset: String,
    /// Exact filter submitted for this page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub filter_formula: String,
}

pub(super) fn decode_page(body: &[u8], size: usize, filter_formula: String) -> Option<RecordPage> {
    let page: ProviderFields = serde_json::from_slice(body).ok()?;
    let records: Vec<ProviderFields> = page.value("records")?;
    let offset = match page.0.get("offset") {
        None => String::new(),
        Some(raw) => serde_json::from_str::<Option<String>>(raw.get())
            .ok()?
            .unwrap_or_default(),
    };
    if offset.len() > 1024 || records.len() > size {
        return None;
    }
    Some(RecordPage {
        records: records
            .into_iter()
            .map(decode_provider_record)
            .collect::<Option<_>>()?,
        offset,
        filter_formula,
    })
}

/// Query one filtered, ordered Airtable page.
pub struct ListRecordsOperation(pub(crate) Arc<Client>);
impl Query for ListRecordsOperation {
    type Input = ListRecordsInput;
    type Output = RecordPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListRecords::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListRecordsInput) -> QueryAttempt<RecordPage> {
        let failure = |kind, message| Failure::new(kind, "airtable", "listRecords", message);
        let Some((body, formula, size)) = input.request() else {
            return QueryAttempt::branch(
                "defect",
                RecordPage::default(),
                Receipt::default(),
                Some(failure(
                    FailureKind::Validation,
                    "Invalid Airtable list parameters",
                )),
            );
        };
        let object_id = format!("{}/{}", input.base_id, input.table_id_or_name);
        let path = format!(
            "/v0/{}/{}/listRecords",
            input.base_id,
            escape_segment(&input.table_id_or_name)
        );
        match self.0.exchange_table(
            call,
            "POST",
            &input.base_id,
            path,
            &object_id,
            Some(body.to_string().into_bytes()),
        ) {
            Ok(body) => {
                let receipt = Receipt {
                    provider_object_id: object_id,
                    ..Receipt::default()
                };
                match decode_page(&body, size, formula) {
                    Some(page) => QueryAttempt::branch("listed", page, receipt, None),
                    None => QueryAttempt::branch(
                        "invalidResponse",
                        RecordPage::default(),
                        receipt,
                        Some(failure(
                            FailureKind::Protocol,
                            "Invalid Airtable list response",
                        )),
                    ),
                }
            }
            Err(outcome) => {
                let error = failure(outcome.kind, outcome.message);
                if outcome.branch.is_empty() {
                    return QueryAttempt::retry(error, outcome.delay);
                }
                let branch = match outcome.branch {
                    "notFound" => "providerRejected",
                    "providerRejected" if outcome.kind == FailureKind::NotFound => "offsetExpired",
                    branch => branch,
                };
                QueryAttempt::branch(branch, RecordPage::default(), outcome.receipt, Some(error))
            }
        }
    }
}

/// Bind a page query and its typed branch targets to a Dex Step.
pub fn new_list_records_step<I>(
    config: QueryStepConfig<I, ListRecordsOperation>,
) -> Result<QueryStep<I, ListRecordsOperation>, ValidationError> {
    if config.connection.provider != "airtable" {
        return Err(ValidationError::new("Airtable provider differs"));
    }
    QueryStep::new(config)
}
