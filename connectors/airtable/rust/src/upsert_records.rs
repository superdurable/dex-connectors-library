// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Record, generated_definitions,
    get_record::decode_provider_record,
    provider_fields::ProviderFields,
    record_exchange::{escape_segment, valid_id, valid_identifier},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::Arc,
};

/// Fields of one record to create or update.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct RecordUpsert {
    /// Replacement JSON values keyed by field name or ID. Use JSON null to clear a field.
    pub fields: BTreeMap<String, Box<RawValue>>,
}
/// Merge one to ten records in the same table.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpsertRecordsInput {
    /// Stable Airtable base ID.
    pub base_id: String,
    /// Stable table ID or literal table name.
    pub table_id_or_name: String,
    /// One to three fields whose values identify each record.
    pub fields_to_merge_on: Vec<String>,
    /// Records and fields to merge.
    pub records: Vec<RecordUpsert>,
    /// Allow Airtable to convert the supplied values to the selected field types.
    pub typecast: bool,
}
/// Records returned by Airtable after matching and writing the requested records.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct UpsertedRecords {
    /// Written records in provider response order.
    pub records: Vec<Record>,
    /// Records created by the answered request.
    pub created_record_ids: Vec<String>,
    /// Records updated by the answered request.
    pub updated_record_ids: Vec<String>,
    /// Recognized attachment warnings in provider order, omitted when empty.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub partial_success_reasons: Vec<String>,
}

#[derive(Serialize)]
struct PatchBody<'a> {
    #[serde(rename = "performUpsert")]
    perform_upsert: MergeFields<'a>,
    records: &'a [RecordUpsert],
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    typecast: bool,
}

#[derive(Serialize)]
struct MergeFields<'a> {
    #[serde(rename = "fieldsToMergeOn")]
    fields_to_merge_on: &'a [String],
}

/// Merge records by stable field values.
pub struct UpsertRecordsOperation(pub(crate) Arc<Client>);
impl Mutation for UpsertRecordsOperation {
    type Input = UpsertRecordsInput;
    type Output = UpsertedRecords;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpsertRecords::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "airtable", "upsertRecords", message);
        if !valid_input(input) {
            return MutationAttempt::branch(
                "defect",
                UpsertedRecords::default(),
                Receipt::default(),
                Some(failure(
                    FailureKind::Validation,
                    "Invalid Airtable record upsert",
                )),
            );
        }
        let body = serde_json::to_vec(&PatchBody {
            perform_upsert: MergeFields {
                fields_to_merge_on: &input.fields_to_merge_on,
            },
            records: &input.records,
            typecast: input.typecast,
        })
        .expect("validated raw JSON cell values");
        let object_id = format!("{}/{}", input.base_id, input.table_id_or_name);
        let path = format!(
            "/v0/{}/{}",
            input.base_id,
            escape_segment(&input.table_id_or_name)
        );
        match self
            .0
            .exchange_table(call, "PATCH", &input.base_id, path, &object_id, Some(body))
        {
            Ok(body) => match decode_upserts(&body, input.records.len()) {
                Some(upserted) => MutationAttempt::branch(
                    "upserted",
                    upserted,
                    Receipt {
                        provider_object_id: object_id,
                        ..Receipt::default()
                    },
                    None,
                ),
                None => MutationAttempt::retry(
                    failure(
                        FailureKind::Protocol,
                        "Invalid Airtable upsert confirmation",
                    ),
                    0.0,
                ),
            },
            Err(outcome) => {
                let retry = outcome.should_retry_write(call);
                let failure = failure(outcome.kind, outcome.message);
                if retry {
                    MutationAttempt::retry(failure, outcome.delay)
                } else {
                    MutationAttempt::branch(
                        if outcome.branch == "notFound" {
                            "providerRejected"
                        } else {
                            outcome.branch
                        },
                        UpsertedRecords::default(),
                        outcome.receipt,
                        Some(failure),
                    )
                }
            }
        }
    }
}
fn valid_input(input: &UpsertRecordsInput) -> bool {
    let merge_fields = &input.fields_to_merge_on;
    if !valid_id(&input.base_id, "app")
        || !valid_identifier(&input.table_id_or_name)
        || !(1..=10).contains(&input.records.len())
        || !(1..=3).contains(&merge_fields.len())
        || merge_fields.iter().any(|name| !valid_identifier(name))
        || merge_fields.iter().collect::<BTreeSet<_>>().len() != merge_fields.len()
    {
        return false;
    }
    let mut keys = BTreeSet::new();
    for record in &input.records {
        if !(1..=500).contains(&record.fields.len())
            || record.fields.keys().any(|name| !valid_identifier(name))
        {
            return false;
        }
        let mut key = Vec::new();
        for field in merge_fields {
            let Some(value) = record.fields.get(field) else {
                return false;
            };
            let compact = compact_cell(value.get());
            if compact == "null" {
                return false;
            }
            key.push(compact);
        }
        if !keys.insert(key) {
            return false;
        }
    }
    true
}
// Preserve JSON number and string spellings when matching Go's compact merge keys.
fn compact_cell(raw: &str) -> String {
    let mut compact = String::new();
    let (mut quoted, mut escaped) = (false, false);
    for ch in raw.chars() {
        if !quoted && ch.is_ascii_whitespace() {
            continue;
        }
        compact.push(ch);
        if escaped {
            escaped = false;
        } else if quoted && ch == '\\' {
            escaped = true;
        } else if ch == '"' {
            quoted = !quoted;
        }
    }
    compact
}
fn decode_upserts(body: &[u8], count: usize) -> Option<UpsertedRecords> {
    let wire: ProviderFields = serde_json::from_slice(body).ok()?;
    let records: Vec<Record> = wire
        .value::<Vec<ProviderFields>>("records")?
        .into_iter()
        .map(decode_provider_record)
        .collect::<Option<_>>()?;
    let created_record_ids: Vec<String> = wire.value("createdrecords")?;
    let updated_record_ids: Vec<String> = wire.value("updatedrecords")?;
    let written: BTreeSet<_> = records.iter().map(|record| &record.id).collect();
    if records.len() != count
        || created_record_ids
            .iter()
            .chain(&updated_record_ids)
            .any(|id| !written.contains(id))
        || created_record_ids
            .iter()
            .any(|id| updated_record_ids.contains(id))
    {
        return None;
    }
    Some(UpsertedRecords {
        records,
        created_record_ids,
        updated_record_ids,
        partial_success_reasons: crate::update_records::attachment_warnings(&wire)?,
    })
}
/// Bind the upsertRecords Mutation to its connection and typed branch targets.
pub fn new_upsert_records_step<I>(
    config: MutationStepConfig<I, UpsertRecordsOperation>,
) -> Result<MutationStep<I, UpsertRecordsOperation>, ValidationError> {
    if config.connection.provider != "airtable" {
        return Err(ValidationError::new("Airtable provider differs"));
    }
    MutationStep::new(config)
}
