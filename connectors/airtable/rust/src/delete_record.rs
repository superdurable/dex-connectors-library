// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, GetRecordInput, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

/// The selected base, table and stable record ID to delete.
pub type DeleteRecordInput = GetRecordInput;

/// Identifies a record confirmed deleted or already absent.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct DeletedRecord {
    /// Stable record ID supplied in the request.
    pub record_id: String,
}

/// Delete one Airtable record and validate the provider's confirmation.
pub struct DeleteRecordOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteRecordOperation {
    type Input = DeleteRecordInput;
    type Output = DeletedRecord;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteRecord::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let deleted = DeletedRecord {
            record_id: input.record_id.clone(),
        };
        match self.0.exchange_record(call, "DELETE", input) {
            Ok(body) => {
                let confirmation = serde_json::from_slice::<ProviderFields>(&body).ok();
                if confirmation.is_some_and(|wire| {
                    wire.value::<String>("id").as_ref() == Some(&input.record_id)
                        && wire.value::<bool>("deleted") == Some(true)
                }) {
                    MutationAttempt::branch(
                        "deleted",
                        deleted,
                        Receipt {
                            provider_object_id: input.record_id.clone(),
                            ..Receipt::default()
                        },
                        None,
                    )
                } else {
                    MutationAttempt::retry(
                        Failure::new(
                            FailureKind::Protocol,
                            "airtable",
                            "deleteRecord",
                            "Invalid Airtable deletion confirmation",
                        ),
                        0.0,
                    )
                }
            }
            Err(outcome) => {
                let repeated = call.attempt().unwrap_or(1) > 1;
                let local_credential_defect =
                    outcome.branch == "defect" && outcome.kind == FailureKind::Authentication;
                let failure =
                    Failure::new(outcome.kind, "airtable", "deleteRecord", outcome.message);
                if outcome.branch.is_empty()
                    || outcome.branch == "invalidResponse"
                    || (outcome.is_http_failure && (!outcome.has_definite_refusal || repeated))
                    || (repeated && local_credential_defect)
                {
                    MutationAttempt::retry(failure, outcome.delay)
                } else if outcome.branch == "notFound" {
                    MutationAttempt::branch(
                        "alreadyAbsent",
                        deleted,
                        outcome.receipt,
                        Some(failure),
                    )
                } else {
                    MutationAttempt::branch(
                        outcome.branch,
                        DeletedRecord::default(),
                        outcome.receipt,
                        Some(failure),
                    )
                }
            }
        }
    }
}
/// Bind the deleteRecord Mutation to its connection and typed branch targets.
pub fn new_delete_record_step<I>(
    config: MutationStepConfig<I, DeleteRecordOperation>,
) -> Result<MutationStep<I, DeleteRecordOperation>, ValidationError> {
    if config.connection.provider != "airtable" {
        return Err(ValidationError::new("Airtable provider differs"));
    }
    MutationStep::new(config)
}
