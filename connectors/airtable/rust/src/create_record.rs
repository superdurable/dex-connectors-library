// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Record, generated_definitions,
    get_record::decode_provider_record,
    record_exchange::{escape_segment, valid_id, valid_identifier},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc};

/// Append one record. A retry after a lost response can create a duplicate.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateRecordInput {
    /// Stable Airtable base ID.
    pub base_id: String,
    /// Stable table ID or literal table name.
    pub table_id_or_name: String,
    /// Field names or IDs mapped to JSON cell values.
    pub fields: BTreeMap<String, Box<RawValue>>,
    /// Allow Airtable to convert values to the selected field types.
    pub typecast: bool,
}
#[derive(Serialize)]
struct CreateBody<'a> {
    fields: &'a BTreeMap<String, Box<RawValue>>,
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    typecast: bool,
}
/// Create a record with durable send accounting and read-back by confirmed ID.
pub struct CreateRecordOperation(pub(crate) Arc<Client>);
impl Mutation for CreateRecordOperation {
    type Input = CreateRecordInput;
    type Output = Record;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateRecord::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Record> {
        let defect = |kind, message| {
            MutationAttempt::branch(
                "defect",
                Record::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        if !valid_id(&input.base_id, "app")
            || !valid_identifier(&input.table_id_or_name)
            || !(1..=500).contains(&input.fields.len())
            || input.fields.keys().any(|field| !valid_identifier(field))
        {
            return defect(FailureKind::Validation, "Invalid Airtable creation fields");
        }
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return defect(
                FailureKind::LocalDefect,
                "Invalid Airtable create checkpoint",
            );
        };
        let checkpoint_retry = || {
            MutationAttempt::retry(
                failure(
                    FailureKind::Availability,
                    "Airtable create checkpoint is unavailable",
                ),
                0.0,
            )
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return checkpoint_retry();
        }
        let id = decision
            .marker
            .as_ref()
            .map_or("", |m| m.provider_id.as_str());
        let path = format!(
            "/v0/{}/{}",
            input.base_id,
            escape_segment(&input.table_id_or_name)
        );
        if !id.is_empty() {
            match self.0.exchange_table(
                call,
                "GET",
                &input.base_id,
                format!("{path}/{}", escape_segment(id)),
                id,
                None,
            ) {
                Ok(body) => match decode(&body).filter(|record| record.id == id) {
                    Some(record) => return created(record),
                    None => {
                        return MutationAttempt::retry(
                            failure(FailureKind::Protocol, "Invalid Airtable read-back"),
                            0.0,
                        );
                    }
                },
                Err(error) if error.branch != "notFound" => {
                    return MutationAttempt::retry(failure(error.kind, error.message), error.delay);
                }
                Err(_) => {}
            }
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return MutationAttempt::uncertain(
                Record::default(),
                failure(
                    FailureKind::Transport,
                    "Earlier Airtable creation cannot be confirmed",
                ),
                receipt(id),
            );
        }
        let body = serde_json::to_vec(&CreateBody {
            fields: &input.fields,
            typecast: input.typecast,
        })
        .expect("validated raw JSON cell values");
        let Ok(result) = fence.dispatch(|deadline| {
            self.0.exchange_before(
                call,
                "POST",
                &input.base_id,
                path,
                "",
                crate::record_exchange::TableRequestBody {
                    bytes: Some(body),
                    write_deadline: Some(deadline),
                },
            )
        }) else {
            return checkpoint_retry();
        };
        let (problem, receipt) = match result {
            Ok(body) => match decode(&body) {
                Some(record) => {
                    // The current response confirms creation even if its checkpoint fails.
                    let _ = fence.record_provider_id(&record.id);
                    return created(record);
                }
                None => (
                    failure(
                        FailureKind::Protocol,
                        "Invalid Airtable create confirmation",
                    ),
                    Receipt::default(),
                ),
            },
            Err(error) => {
                let problem = failure(error.kind, error.message);
                let first = decision.prior_send_upper_bound == 0;
                if error.can_resend
                    || (first && (error.branch == "defect" || error.has_definite_refusal))
                {
                    if fence.record_can_resend().is_err() {
                        return checkpoint_retry();
                    }
                    if error.can_resend {
                        return MutationAttempt::retry(problem, error.delay);
                    }
                    let branch = if error.branch == "defect" {
                        "defect"
                    } else {
                        "providerRejected"
                    };
                    return MutationAttempt::branch(
                        branch,
                        Record::default(),
                        error.receipt,
                        Some(problem),
                    );
                }
                (problem, error.receipt)
            }
        };
        if decision.prior_send_upper_bound + 1 >= call.max_sends() {
            MutationAttempt::uncertain(Record::default(), problem, receipt)
        } else {
            MutationAttempt::retry(problem, 0.0)
        }
    }
}
fn decode(body: &[u8]) -> Option<Record> {
    decode_provider_record(serde_json::from_slice(body).ok()?)
}
fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "airtable", "createRecord", message)
}
fn receipt(id: &str) -> Receipt {
    Receipt {
        provider_object_id: id.into(),
        ..Receipt::default()
    }
}
fn created(record: Record) -> MutationAttempt<Record> {
    let receipt = receipt(&record.id);
    MutationAttempt::branch("created", record, receipt, None)
}
/// Bind createRecord to a named connection and the application's branch targets.
pub fn new_create_record_step<I>(
    config: MutationStepConfig<I, CreateRecordOperation>,
) -> Result<MutationStep<I, CreateRecordOperation>, ValidationError> {
    if config.connection.provider != "airtable" {
        return Err(ValidationError::new("Airtable provider differs"));
    }
    MutationStep::new(config)
}
