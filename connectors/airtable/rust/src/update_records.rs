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

/// Absolute field replacements for a single existing record.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct RecordUpdate {
    /// Stable Airtable record ID.
    pub id: String,
    /// Replacement JSON values keyed by field name or ID. Use JSON null to clear a field.
    pub fields: BTreeMap<String, Box<RawValue>>,
}
/// Update one to ten distinct records in the same table.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateRecordsInput {
    /// Stable Airtable base ID.
    pub base_id: String,
    /// Stable table ID or literal table name.
    pub table_id_or_name: String,
    /// Records and fields to update.
    pub records: Vec<RecordUpdate>,
    /// Allow Airtable to convert the supplied values to the selected field types.
    pub typecast: bool,
}
/// Records returned by Airtable after updating the requested fields.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct UpdatedRecords {
    /// Updated records in provider response order.
    pub records: Vec<Record>,
    /// Recognized attachment warnings in provider order, omitted when empty.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub partial_success_reasons: Vec<String>,
}

#[derive(Serialize)]
struct PatchBody<'a> {
    records: &'a [RecordUpdate],
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    typecast: bool,
}

/// Replace the supplied fields while preserving all other fields.
pub struct UpdateRecordsOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateRecordsOperation {
    type Input = UpdateRecordsInput;
    type Output = UpdatedRecords;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateRecords::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "airtable", "updateRecords", message);
        let ids: BTreeSet<&str> = input
            .records
            .iter()
            .map(|record| record.id.as_str())
            .collect();
        if !valid_id(&input.base_id, "app")
            || !valid_identifier(&input.table_id_or_name)
            || !(1..=10).contains(&input.records.len())
            || ids.len() != input.records.len()
            || input.records.iter().any(|record| {
                !valid_id(&record.id, "rec")
                    || !(1..=500).contains(&record.fields.len())
                    || record.fields.keys().any(|name| !valid_identifier(name))
            })
        {
            return MutationAttempt::branch(
                "defect",
                UpdatedRecords::default(),
                Receipt::default(),
                Some(failure(
                    FailureKind::Validation,
                    "Invalid Airtable record update",
                )),
            );
        }
        let body = serde_json::to_vec(&PatchBody {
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
            Ok(body) => match decode_updates(&body, &ids) {
                Some(updated) => MutationAttempt::branch(
                    "updated",
                    updated,
                    Receipt {
                        provider_object_id: object_id,
                        ..Receipt::default()
                    },
                    None,
                ),
                None => MutationAttempt::retry(
                    failure(
                        FailureKind::Protocol,
                        "Invalid Airtable update confirmation",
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
                        outcome.branch,
                        UpdatedRecords::default(),
                        outcome.receipt,
                        Some(failure),
                    )
                }
            }
        }
    }
}
fn decode_updates(body: &[u8], ids: &BTreeSet<&str>) -> Option<UpdatedRecords> {
    let wire: ProviderFields = serde_json::from_slice(body).ok()?;
    let records: Vec<Record> = wire
        .value::<Vec<ProviderFields>>("records")?
        .into_iter()
        .map(decode_provider_record)
        .collect::<Option<_>>()?;
    let returned_ids: BTreeSet<_> = records.iter().map(|record| record.id.as_str()).collect();
    if records.len() != ids.len() || returned_ids != *ids {
        return None;
    }
    Some(UpdatedRecords {
        records,
        partial_success_reasons: attachment_warnings(&wire)?,
    })
}
pub(crate) fn attachment_warnings(wire: &ProviderFields) -> Option<Vec<String>> {
    let mut reasons = Vec::new();
    if let Some(raw) = wire.0.get("details")
        && let Some(details) = serde_json::from_str::<Option<ProviderFields>>(raw.get()).ok()?
    {
        let message = details
            .0
            .get("message")
            .map(|v| serde_json::from_str::<Option<String>>(v.get()))
            .transpose()
            .ok()?
            .flatten();
        let reported = details
            .0
            .get("reasons")
            .map(|v| serde_json::from_str::<Option<Vec<Option<String>>>>(v.get()))
            .transpose()
            .ok()?
            .flatten();
        if message.as_deref() == Some("partialSuccess") {
            for reason in reported.unwrap_or_default().into_iter().flatten() {
                if matches!(
                    reason.as_str(),
                    "attachmentsFailedUploading" | "attachmentUploadRateIsTooHigh"
                ) && !reasons.contains(&reason)
                {
                    reasons.push(reason);
                }
            }
        }
    }
    Some(reasons)
}
/// Bind the updateRecords Mutation to its connection and typed branch targets.
pub fn new_update_records_step<I>(
    config: MutationStepConfig<I, UpdateRecordsOperation>,
) -> Result<MutationStep<I, UpdateRecordsOperation>, ValidationError> {
    if config.connection.provider != "airtable" {
        return Err(ValidationError::new("Airtable provider differs"));
    }
    MutationStep::new(config)
}
