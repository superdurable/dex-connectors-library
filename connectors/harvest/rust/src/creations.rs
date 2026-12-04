// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    deletes::{definite_refusal, harvest_mutation_step},
    generated_definitions as definitions,
    models::*,
    provider_fields::BalanceFields,
    records,
    updates::valid_field,
};
use dex_connectors_sdk::{
    self as sdk, Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
    singledispatch::{DecisionKind, Fence},
};
use serde::Serialize;
use serde_json::{Map, Value};
use std::{marker::PhantomData, sync::Arc, time::SystemTime};

/// Creates a Harvest record within the Step send budget and recovers checkpointed resource IDs.
pub struct HarvestCreation<I, O> {
    client: Arc<Client>,
    definition: fn() -> MutationDefinition,
    path: &'static str,
    decode: fn(BalanceFields) -> Option<O>,
    identifier: fn(&O) -> i64,
    input: PhantomData<fn(I)>,
}
impl<I: Serialize, O: sdk::dex_sdk::Value + Default + Clone> Mutation for HarvestCreation<I, O> {
    type Input = I;
    type Output = O;
    fn definition(&self) -> MutationDefinition {
        (self.definition)()
    }
    fn idempotency_key(&self, id: &CallId, _: &I) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &I) -> MutationAttempt<O> {
        let definition = self.definition();
        let operation = &definition.operation.operation_id;
        let failure = |kind, message| Failure::new(kind, "harvest", operation, message);
        let branch = |name, kind, message| {
            MutationAttempt::branch(
                name,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message| MutationAttempt::retry(failure(kind, message), 0.0);
        let Some(body) = serde_json::to_value(input)
            .ok()
            .and_then(|v| create_fields(v, operation))
            .and_then(|v| serde_json::to_vec(&v).ok())
        else {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid Harvest creation fields",
            );
        };
        let Ok(fence) = Fence::new_requiring_dispatch_checkpoint(
            call,
            definition.step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return branch(
                "defect",
                FailureKind::LocalDefect,
                "Harvest dispatch checkpoint is unavailable",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Transport,
                "Cannot trust the prior creation checkpoint",
            );
        }
        let id = decision
            .marker
            .as_ref()
            .map(|m| m.provider_id.as_str())
            .unwrap_or_default();
        if !id.is_empty()
            && let Some(record) = self.recover(call, id)
        {
            return MutationAttempt::branch("created", record, Receipt::default(), None);
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return MutationAttempt::uncertain(
                O::default(),
                failure(
                    FailureKind::Transport,
                    "Earlier Harvest creation cannot be confirmed",
                ),
                Receipt::default(),
            );
        }
        if !id.is_empty() {
            return retry(
                FailureKind::Transport,
                "Created Harvest record is not visible",
            );
        }
        let prior = decision.prior_send_upper_bound;
        let unknown = |kind, message| {
            if prior + 1 < call.max_sends() {
                retry(kind, message)
            } else {
                MutationAttempt::uncertain(O::default(), failure(kind, message), Receipt::default())
            }
        };
        let key = match self.client.credentials.resolve(call) {
            Ok(key) if providerhttp::is_header_safe_credential(key.reveal()) => key,
            _ if prior > 0 => {
                return retry(
                    FailureKind::Authentication,
                    "Cannot authenticate an unconfirmed creation",
                );
            }
            _ => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Harvest credentials",
                );
            }
        };
        let request = self
            .client
            .account_request("POST", self.path, &key)
            .header("Content-Type", "application/json")
            .body(body);
        let mut response = match fence
            .dispatch(|deadline| self.client.http.send_traced_before(&request, deadline))
        {
            Err(_) => return retry(FailureKind::Availability, "Harvest dispatch did not start"),
            Ok(Err(error)) if error.is_provably_not_sent() && fence.record_can_resend().is_ok() => {
                return retry(FailureKind::Transport, "Harvest request was not sent");
            }
            Ok(Err(_)) => {
                return unknown(
                    FailureKind::Transport,
                    "Harvest creation outcome is unknown",
                );
            }
            Ok(Ok(response)) => response,
        };
        let status = response.status();
        if matches!(status, 429 | 503) {
            if fence.record_can_resend().is_err() {
                return retry(
                    FailureKind::Availability,
                    "Cannot checkpoint deferred creation",
                );
            }
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return MutationAttempt::retry(
                failure(
                    if status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    "Harvest deferred creation",
                ),
                delay,
            );
        }
        let limit = self.client.config.max_response_bytes;
        if status >= 400 {
            if prior == 0
                && matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
                && providerhttp::read_bounded_body(&mut response, limit.min(65536))
                    .ok()
                    .is_some_and(|body| definite_refusal(&body, status))
            {
                if fence.record_can_resend().is_err() {
                    return retry(
                        FailureKind::Availability,
                        "Cannot checkpoint provider rejection",
                    );
                }
                return branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Harvest rejected the creation",
                );
            }
            return unknown(
                FailureKind::Availability,
                "Harvest creation outcome is unknown",
            );
        }
        if status != 201 {
            return unknown(FailureKind::Protocol, "Unexpected Harvest creation status");
        }
        let Ok(body) = providerhttp::read_bounded_body(&mut response, limit) else {
            return unknown(
                FailureKind::Transport,
                "Harvest creation response was interrupted",
            );
        };
        let Some(record) = serde_json::from_str(&String::from_utf8_lossy(&body))
            .ok()
            .and_then(self.decode)
        else {
            return unknown(
                FailureKind::Protocol,
                "Invalid Harvest creation confirmation",
            );
        };
        // The response confirms acceptance even when checkpointing its ID fails.
        let _ = fence.record_provider_id(&(self.identifier)(&record).to_string());
        MutationAttempt::branch("created", record, Receipt::default(), None)
    }
}
impl<I, O> HarvestCreation<I, O> {
    fn recover(&self, call: &Call<'_>, id: &str) -> Option<O> {
        let number = id.parse::<i64>().ok()?;
        if number <= 0 || number.to_string() != id {
            return None;
        }
        let key = self.client.credentials.resolve(call).ok()?;
        if !providerhttp::is_header_safe_credential(key.reveal()) {
            return None;
        }
        let request = self
            .client
            .account_request("GET", &format!("{}/{id}", self.path), &key);
        let mut response = self.client.http.send_traced(&request).ok()?;
        if response.status() != 200 {
            return None;
        }
        let body =
            providerhttp::read_bounded_body(&mut response, self.client.config.max_response_bytes)
                .ok()?;
        serde_json::from_str(&String::from_utf8_lossy(&body))
            .ok()
            .and_then(self.decode)
    }
}

fn create_fields(input: Value, operation: &str) -> Option<Map<String, Value>> {
    let Value::Object(fields) = input else {
        return None;
    };
    let mut payload = Map::new();
    for (key, value) in fields {
        if key == "lineItems" {
            let Value::Array(lines) = value else {
                return None;
            };
            if lines.is_empty() || lines.len() > 100 {
                return None;
            }
            let items = lines
                .into_iter()
                .map(|item| create_fields(item, operation).map(Value::Object))
                .collect::<Option<Vec<_>>>()?;
            payload.insert("line_items".to_owned(), Value::Array(items));
            continue;
        }
        if !valid_create_field(&key, &value)
            || (key == "email" && operation == "createUser" && value == "")
        {
            return None;
        }
        if value == "" {
            continue;
        }
        let mut provider_key = String::new();
        if key == "categoryId" {
            provider_key.push_str("expense_category_id");
        } else {
            for c in key.chars() {
                if c.is_ascii_uppercase() {
                    provider_key.push('_');
                }
                provider_key.push(c.to_ascii_lowercase());
            }
        }
        payload.insert(provider_key, value);
    }
    if payload.contains_key("due_date")
        && payload.get("payment_term").is_some_and(|v| v != "custom")
    {
        return None;
    }
    if let Some(start) = payload.get("started_time")
        && minutes(start.as_str()?)? >= minutes(payload.get("ended_time")?.as_str()?)?
    {
        return None;
    }
    Some(payload)
}
fn minutes(value: &str) -> Option<u16> {
    let (h, m) = value.split_once(':')?;
    if !(1..=2).contains(&h.len())
        || m.len() != 2
        || !h.bytes().chain(m.bytes()).all(|c| c.is_ascii_digit())
    {
        return None;
    }
    let h = h.parse::<u16>().ok()?;
    let m = m.parse::<u16>().ok()?;
    (h < 24 && m < 60).then_some(h * 60 + m)
}
fn valid_create_field(key: &str, value: &Value) -> bool {
    match key {
        "clientId" | "categoryId" => value.as_i64().is_some_and(|n| n > 0),
        "isBillable" | "taxed" => value.is_boolean(),
        "billBy" => matches!(
            value.as_str(),
            Some("Project" | "Tasks" | "People" | "none")
        ),
        "budgetBy" => matches!(
            value.as_str(),
            Some("project" | "project_cost" | "task" | "task_fees" | "person" | "none")
        ),
        "startedTime" | "endedTime" => value.as_str().and_then(minutes).is_some(),
        "kind" => valid_field("name", value),
        "description" => value.as_str().is_some_and(|s| s.len() <= 5000),
        "quantity" | "hours" => valid_field("totalCost", value),
        "unitPrice" => valid_field("defaultHourlyRate", value),
        _ => valid_field(key, value),
    }
}
impl Client {
    /// Bind the createClient Mutation to this account.
    pub fn create_client(self: &Arc<Self>) -> HarvestCreation<CreateClientInput, ClientRecord> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateClient::definition,
            path: "/clients",
            decode: records::client_record,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createContact Mutation to this account.
    pub fn create_contact(self: &Arc<Self>) -> HarvestCreation<CreateContactInput, ContactRecord> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateContact::definition,
            path: "/contacts",
            decode: records::contact_record,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createEstimate Mutation to this account.
    pub fn create_estimate(
        self: &Arc<Self>,
    ) -> HarvestCreation<CreateEstimateInput, EstimateRecord> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateEstimate::definition,
            path: "/estimates",
            decode: records::estimate_record,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createExpense Mutation to this account.
    pub fn create_expense(self: &Arc<Self>) -> HarvestCreation<CreateExpenseInput, ExpenseRecord> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateExpense::definition,
            path: "/expenses",
            decode: records::expense_record,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createInvoice Mutation to this account.
    pub fn create_invoice(self: &Arc<Self>) -> HarvestCreation<CreateInvoiceInput, InvoiceRecord> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateInvoice::definition,
            path: "/invoices",
            decode: records::invoice_record,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createProject Mutation to this account.
    pub fn create_project(self: &Arc<Self>) -> HarvestCreation<CreateProjectInput, Project> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateProject::definition,
            path: "/projects",
            decode: records::project,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createTask Mutation to this account.
    pub fn create_task(self: &Arc<Self>) -> HarvestCreation<CreateTaskInput, TaskRecord> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateTask::definition,
            path: "/tasks",
            decode: records::task_record,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createTimeEntryByDuration Mutation to this account.
    pub fn create_time_entry_by_duration(
        self: &Arc<Self>,
    ) -> HarvestCreation<CreateTimeEntryByDurationInput, TimeEntry> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateTimeEntryByDuration::definition,
            path: "/time_entries",
            decode: records::time_entry,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createTimeEntryByStartEnd Mutation to this account.
    pub fn create_time_entry_by_start_end(
        self: &Arc<Self>,
    ) -> HarvestCreation<CreateTimeEntryByStartEndInput, TimeEntry> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateTimeEntryByStartEnd::definition,
            path: "/time_entries",
            decode: records::time_entry,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
    /// Bind the createUser Mutation to this account.
    pub fn create_user(self: &Arc<Self>) -> HarvestCreation<CreateUserInput, UserRecord> {
        HarvestCreation {
            client: self.clone(),
            definition: definitions::CreateUser::definition,
            path: "/users",
            decode: records::user_record,
            identifier: |record| record.id,
            input: PhantomData,
        }
    }
}
/// Configure the createClient Step and its created branch.
pub fn new_create_client_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateClientInput, ClientRecord>>,
) -> Result<MutationStep<I, HarvestCreation<CreateClientInput, ClientRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the createContact Step and its created branch.
pub fn new_create_contact_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateContactInput, ContactRecord>>,
) -> Result<MutationStep<I, HarvestCreation<CreateContactInput, ContactRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the createEstimate Step and its created branch.
pub fn new_create_estimate_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateEstimateInput, EstimateRecord>>,
) -> Result<MutationStep<I, HarvestCreation<CreateEstimateInput, EstimateRecord>>, ValidationError>
{
    harvest_mutation_step(config)
}
/// Configure the createExpense Step and its created branch.
pub fn new_create_expense_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateExpenseInput, ExpenseRecord>>,
) -> Result<MutationStep<I, HarvestCreation<CreateExpenseInput, ExpenseRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the createInvoice Step and its created branch.
pub fn new_create_invoice_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateInvoiceInput, InvoiceRecord>>,
) -> Result<MutationStep<I, HarvestCreation<CreateInvoiceInput, InvoiceRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the createProject Step and its created branch.
pub fn new_create_project_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateProjectInput, Project>>,
) -> Result<MutationStep<I, HarvestCreation<CreateProjectInput, Project>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the createTask Step and its created branch.
pub fn new_create_task_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateTaskInput, TaskRecord>>,
) -> Result<MutationStep<I, HarvestCreation<CreateTaskInput, TaskRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the createTimeEntryByDuration Step and its created branch.
pub fn new_create_time_entry_by_duration_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateTimeEntryByDurationInput, TimeEntry>>,
) -> Result<
    MutationStep<I, HarvestCreation<CreateTimeEntryByDurationInput, TimeEntry>>,
    ValidationError,
> {
    harvest_mutation_step(config)
}
/// Configure the createTimeEntryByStartEnd Step and its created branch.
pub fn new_create_time_entry_by_start_end_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateTimeEntryByStartEndInput, TimeEntry>>,
) -> Result<
    MutationStep<I, HarvestCreation<CreateTimeEntryByStartEndInput, TimeEntry>>,
    ValidationError,
> {
    harvest_mutation_step(config)
}
/// Configure the createUser Step and its created branch.
pub fn new_create_user_step<I>(
    config: MutationStepConfig<I, HarvestCreation<CreateUserInput, UserRecord>>,
) -> Result<MutationStep<I, HarvestCreation<CreateUserInput, UserRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
