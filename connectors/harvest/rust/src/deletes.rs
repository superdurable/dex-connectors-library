// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions as definitions, models::*, provider_fields::BalanceFields,
};
use dex_connectors_sdk::{
    self as sdk, Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
};
use serde_json::{Value, value::RawValue};
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// Delete one Harvest resource. A confirmed absence on a later Dex attempt completes the deletion.
pub struct HarvestDelete<I, O> {
    client: Arc<Client>,
    definition: fn() -> MutationDefinition,
    collection: &'static str,
    suffix: &'static str,
    id: fn(&I) -> i64,
    result: fn(i64) -> O,
}
impl<I, O: sdk::dex_sdk::Value + Clone> Mutation for HarvestDelete<I, O> {
    type Input = I;
    type Output = O;
    fn definition(&self) -> MutationDefinition {
        (self.definition)()
    }
    fn idempotency_key(&self, id: &CallId, _: &I) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &I) -> MutationAttempt<O> {
        let operation = self.definition().operation.operation_id;
        let failure = |kind, reason| Failure::new(kind, "harvest", &operation, reason);
        let fail = |branch, kind, reason| {
            MutationAttempt::branch(
                branch,
                (self.result)(0),
                Receipt::default(),
                Some(failure(kind, reason)),
            )
        };
        let retry = |kind, reason, delay| MutationAttempt::retry(failure(kind, reason), delay);
        let id = (self.id)(input);
        if id <= 0 {
            return fail(
                "defect",
                FailureKind::Validation,
                "Harvest ID must be positive",
            );
        }
        let key = match self.client.credentials.resolve(call) {
            Ok(key) if providerhttp::is_header_safe_credential(key.reveal()) => key,
            _ => {
                return fail(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Harvest credentials",
                );
            }
        };
        let path = format!("{}/{id}{}", self.collection, self.suffix);
        let request = self.client.account_request("DELETE", &path, &key);
        let mut response = match self.client.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, "Harvest request failed", 0.0),
        };
        let status = response.status();
        let deleted =
            || MutationAttempt::branch("deleted", (self.result)(id), Receipt::default(), None);
        match status {
            200 | 204 => deleted(),
            429 | 503 => {
                let delay = providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                );
                retry(
                    if status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    "Harvest deferred the deletion",
                    delay,
                )
            }
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422 => {
                let limit = self.client.config.max_response_bytes.min(65536);
                if !providerhttp::read_bounded_body(&mut response, limit)
                    .ok()
                    .is_some_and(|body| definite_refusal(&body, status))
                {
                    return retry(
                        FailureKind::Availability,
                        "Harvest deletion outcome is unknown",
                        0.0,
                    );
                }
                if status != 404 {
                    return fail(
                        "providerRejected",
                        FailureKind::ProviderRejection,
                        "Harvest rejected the deletion",
                    );
                }
                if call.attempt().unwrap_or(1) > 1 {
                    return deleted();
                }
                fail(
                    "notFound",
                    FailureKind::NotFound,
                    "Harvest record was not found",
                )
            }
            400.. => retry(
                FailureKind::Availability,
                "Harvest deletion outcome is unknown",
                0.0,
            ),
            _ => retry(
                FailureKind::Protocol,
                "Unexpected Harvest deletion status",
                0.0,
            ),
        }
    }
}
pub(super) fn definite_refusal(body: &[u8], status: u16) -> bool {
    let Ok(envelope) =
        serde_json::from_str::<BTreeMap<String, Box<RawValue>>>(&String::from_utf8_lossy(body))
    else {
        return false;
    };
    let Some(error) = envelope.get("error").filter(|_| envelope.len() == 1) else {
        return false;
    };
    if let Ok(Value::String(message)) = serde_json::from_str(error.get()) {
        return !message.trim().is_empty();
    }
    let Ok(fields) = serde_json::from_str::<BalanceFields>(error.get()) else {
        return false;
    };
    fields.optional::<i64>("code").ok().flatten() == Some(i64::from(status))
        && fields
            .optional::<String>("status")
            .ok()
            .flatten()
            .is_some_and(|text| !text.is_empty())
}
impl Client {
    /// Bind the deleteClient Mutation to this account.
    pub fn delete_client(self: &Arc<Self>) -> HarvestDelete<DeleteClientInput, DeletedClient> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteClient::definition,
            collection: "/clients",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedClient { id },
        }
    }
    /// Bind the deleteProject Mutation to this account.
    pub fn delete_project(self: &Arc<Self>) -> HarvestDelete<DeleteProjectInput, DeletedProject> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteProject::definition,
            collection: "/projects",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedProject { id },
        }
    }
    /// Bind the deleteTimeEntry Mutation to this account.
    pub fn delete_time_entry(
        self: &Arc<Self>,
    ) -> HarvestDelete<DeleteTimeEntryInput, DeletedTimeEntry> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteTimeEntry::definition,
            collection: "/time_entries",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedTimeEntry { id },
        }
    }
    /// Bind the deleteTimeEntryExternalReference Mutation to this account.
    pub fn delete_time_entry_external_reference(
        self: &Arc<Self>,
    ) -> HarvestDelete<DeleteTimeEntryInput, DeletedTimeEntryExternalReference> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteTimeEntryExternalReference::definition,
            collection: "/time_entries",
            suffix: "/external_reference",
            id: |input| input.id,
            result: |id| DeletedTimeEntryExternalReference { id },
        }
    }
    /// Bind the deleteUser Mutation to this account.
    pub fn delete_user(self: &Arc<Self>) -> HarvestDelete<DeleteUserInput, DeletedUser> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteUser::definition,
            collection: "/users",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedUser { id },
        }
    }
    /// Bind the deleteContact Mutation to this account.
    pub fn delete_contact(self: &Arc<Self>) -> HarvestDelete<DeleteContactInput, DeletedContact> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteContact::definition,
            collection: "/contacts",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedContact { id },
        }
    }
    /// Bind the deleteTask Mutation to this account.
    pub fn delete_task(self: &Arc<Self>) -> HarvestDelete<DeleteTaskInput, DeletedTask> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteTask::definition,
            collection: "/tasks",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedTask { id },
        }
    }
    /// Bind the deleteInvoice Mutation to this account.
    pub fn delete_invoice(self: &Arc<Self>) -> HarvestDelete<DeleteInvoiceInput, DeletedInvoice> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteInvoice::definition,
            collection: "/invoices",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedInvoice { id },
        }
    }
    /// Bind the deleteExpense Mutation to this account.
    pub fn delete_expense(self: &Arc<Self>) -> HarvestDelete<DeleteExpenseInput, DeletedExpense> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteExpense::definition,
            collection: "/expenses",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedExpense { id },
        }
    }
    /// Bind the deleteEstimate Mutation to this account.
    pub fn delete_estimate(
        self: &Arc<Self>,
    ) -> HarvestDelete<DeleteEstimateInput, DeletedEstimate> {
        HarvestDelete {
            client: self.clone(),
            definition: definitions::DeleteEstimate::definition,
            collection: "/estimates",
            suffix: "",
            id: |input| input.id,
            result: |id| DeletedEstimate { id },
        }
    }
}
/// Configure the deleteClient Step, including its deleted branch.
pub fn new_delete_client_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteClientInput, DeletedClient>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteClientInput, DeletedClient>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the deleteProject Step, including its deleted branch.
pub fn new_delete_project_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteProjectInput, DeletedProject>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteProjectInput, DeletedProject>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the deleteTimeEntry Step, including its deleted branch.
pub fn new_delete_time_entry_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteTimeEntryInput, DeletedTimeEntry>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteTimeEntryInput, DeletedTimeEntry>>, ValidationError>
{
    harvest_mutation_step(config)
}
/// Configure the deleteTimeEntryExternalReference Step, including its deleted branch.
pub fn new_delete_time_entry_external_reference_step<I>(
    config: MutationStepConfig<
        I,
        HarvestDelete<DeleteTimeEntryInput, DeletedTimeEntryExternalReference>,
    >,
) -> Result<
    MutationStep<I, HarvestDelete<DeleteTimeEntryInput, DeletedTimeEntryExternalReference>>,
    ValidationError,
> {
    harvest_mutation_step(config)
}
/// Configure the deleteUser Step, including its deleted branch.
pub fn new_delete_user_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteUserInput, DeletedUser>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteUserInput, DeletedUser>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the deleteContact Step, including its deleted branch.
pub fn new_delete_contact_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteContactInput, DeletedContact>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteContactInput, DeletedContact>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the deleteTask Step, including its deleted branch.
pub fn new_delete_task_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteTaskInput, DeletedTask>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteTaskInput, DeletedTask>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the deleteInvoice Step, including its deleted branch.
pub fn new_delete_invoice_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteInvoiceInput, DeletedInvoice>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteInvoiceInput, DeletedInvoice>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the deleteExpense Step, including its deleted branch.
pub fn new_delete_expense_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteExpenseInput, DeletedExpense>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteExpenseInput, DeletedExpense>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the deleteEstimate Step, including its deleted branch.
pub fn new_delete_estimate_step<I>(
    config: MutationStepConfig<I, HarvestDelete<DeleteEstimateInput, DeletedEstimate>>,
) -> Result<MutationStep<I, HarvestDelete<DeleteEstimateInput, DeletedEstimate>>, ValidationError> {
    harvest_mutation_step(config)
}
pub(super) fn harvest_mutation_step<I, M: Mutation>(
    config: MutationStepConfig<I, M>,
) -> Result<MutationStep<I, M>, ValidationError> {
    if config.connection.provider != "harvest" {
        return Err(ValidationError::new("Harvest connection provider differs"));
    }
    MutationStep::new(config)
}
