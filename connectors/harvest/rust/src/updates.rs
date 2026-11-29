// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    deletes::{definite_refusal, harvest_mutation_step},
    generated_definitions as definitions,
    models::*,
    provider_fields::BalanceFields,
    records,
};
use dex_connectors_sdk::{
    self as sdk, Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
};
use serde::Serialize;
use serde_json::{Map, Value};
use std::{marker::PhantomData, net::IpAddr, sync::Arc, time::SystemTime};

/// Sets absolute fields and returns the provider-confirmed Harvest record.
pub struct HarvestUpdate<I, O> {
    client: Arc<Client>,
    definition: fn() -> MutationDefinition,
    collection: &'static str,
    decode: fn(BalanceFields) -> Option<O>,
    input: PhantomData<fn(I)>,
}
impl<I: Serialize, O: sdk::dex_sdk::Value + Clone + Default> Mutation for HarvestUpdate<I, O> {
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
        let Some((path, body)) = patch_request(self.collection, input) else {
            return MutationAttempt::branch(
                "defect",
                O::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "harvest",
                    &operation,
                    "Invalid Harvest update fields",
                )),
            );
        };
        self.client
            .dispatch_patch(call, &operation, &path, Some(body), "updated", self.decode)
    }
}

impl Client {
    pub(super) fn dispatch_patch<O: sdk::dex_sdk::Value + Clone + Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        body: Option<Vec<u8>>,
        success: &str,
        decode: fn(BalanceFields) -> Option<O>,
    ) -> MutationAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "harvest", operation, message);
        let fail = |branch, kind, message| {
            MutationAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message, delay| MutationAttempt::retry(failure(kind, message), delay);
        let key = match self.credentials.resolve(call) {
            Ok(key) if providerhttp::is_header_safe_credential(key.reveal()) => key,
            _ => {
                return fail(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Harvest credentials",
                );
            }
        };
        let mut request = self.account_request("PATCH", path, &key);
        if let Some(payload) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(payload);
        }
        let mut response = match self.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, "Harvest request failed", 0.0),
        };
        let status = response.status();
        match status {
            200 | 204 => {
                let Ok(body) =
                    providerhttp::read_bounded_body(&mut response, self.config.max_response_bytes)
                else {
                    return retry(
                        FailureKind::Transport,
                        "Harvest update response was interrupted",
                        0.0,
                    );
                };
                let Some(record) = serde_json::from_str(&String::from_utf8_lossy(&body))
                    .ok()
                    .and_then(decode)
                else {
                    return retry(
                        FailureKind::Protocol,
                        "Invalid Harvest update confirmation",
                        0.0,
                    );
                };
                MutationAttempt::branch(success, record, Receipt::default(), None)
            }
            429 | 503 => retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Harvest deferred the update",
                providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                ),
            ),
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422 => {
                let limit = self.config.max_response_bytes.min(65536);
                if !providerhttp::read_bounded_body(&mut response, limit)
                    .ok()
                    .is_some_and(|body| definite_refusal(&body, status))
                {
                    return retry(
                        FailureKind::Availability,
                        "Harvest update outcome is unknown",
                        0.0,
                    );
                }
                if status == 404 {
                    return fail(
                        if path == "/company" {
                            "providerRejected"
                        } else {
                            "notFound"
                        },
                        FailureKind::NotFound,
                        "Harvest record was not found",
                    );
                }
                fail(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Harvest rejected the update",
                )
            }
            400.. => retry(
                FailureKind::Availability,
                "Harvest update outcome is unknown",
                0.0,
            ),
            _ => retry(
                FailureKind::Protocol,
                "Unexpected Harvest update status",
                0.0,
            ),
        }
    }
}
fn patch_request(collection: &str, input: &impl Serialize) -> Option<(String, Vec<u8>)> {
    let Value::Object(mut fields) = serde_json::to_value(input).ok()? else {
        return None;
    };
    let path = if collection == "/company" {
        collection.to_owned()
    } else {
        let id = fields.remove("id")?.as_i64()?;
        if id <= 0 {
            return None;
        }
        format!("{collection}/{id}")
    };
    if fields.is_empty() {
        return None;
    }
    let mut payload = Map::new();
    for (field, value) in fields {
        if !valid_field(&field, &value) {
            return None;
        }
        let mut key = String::new();
        if field == "weeklyCapacitySeconds" {
            key.push_str("weekly_capacity");
        } else {
            for ch in field.chars() {
                if ch.is_ascii_uppercase() {
                    key.push('_');
                }
                key.push(ch.to_ascii_lowercase());
            }
        }
        payload.insert(key, value);
    }
    if payload
        .get("due_date")
        .and_then(Value::as_str)
        .is_some_and(|s| !s.is_empty())
        && payload
            .get("payment_term")
            .and_then(Value::as_str)
            .is_some_and(|s| !matches!(s, "" | "custom"))
    {
        return None;
    }
    Some((path, serde_json::to_vec(&payload).ok()?))
}
pub(super) fn valid_field(key: &str, value: &Value) -> bool {
    match key {
        "isActive"
        | "isDefault"
        | "billableByDefault"
        | "isContractor"
        | "wantsTimestampTimers"
        | "billable" => value.is_boolean(),
        "taskId" | "projectId" => value.as_i64().is_some_and(|n| n > 0),
        "weeklyCapacitySeconds" => value.as_i64().is_some_and(|n| (1..=604800).contains(&n)),
        "hours" | "defaultHourlyRate" | "totalCost" => value
            .as_f64()
            .is_some_and(|n| n.is_finite() && n >= 0.0 && (key != "totalCost" || n > 0.0)),
        _ => value.as_str().is_some_and(|s| match key {
            "name" | "firstName" | "lastName" => !s.trim().is_empty() && s.len() <= 255,
            "code" => s.len() <= 255,
            "address" | "notes" => s.len() <= 10000,
            "subject" => s.len() <= 500,
            "number" => s.len() <= 100,
            "currency" => s.is_empty() || s.len() == 3 && s.bytes().all(|c| c.is_ascii_uppercase()),
            "dueDate" | "spentDate" => key == "dueDate" && s.is_empty() || records::valid_date(s),
            "paymentTerm" => matches!(
                s,
                "" | "custom" | "upon receipt" | "net 15" | "net 30" | "net 45" | "net 60"
            ),
            "email" => valid_email(s),
            _ => false,
        }),
    }
}
fn valid_email(s: &str) -> bool {
    if s.is_empty() {
        return true;
    }
    if s.len() > 320 {
        return false;
    }
    let Some((local, domain)) = s.split_once('@') else {
        return false;
    };
    let dot_atom = |v: &str| {
        v.split('.').all(|atom| {
            !atom.is_empty()
                && atom.chars().all(|c| {
                    !c.is_ascii() || c.is_ascii_graphic() && !r#"()<>[]:;@\","#.contains(c)
                })
        })
    };
    dot_atom(local)
        && match domain.strip_prefix('[').and_then(|s| s.strip_suffix(']')) {
            Some(ip) => ip.parse::<IpAddr>().is_ok(),
            None => dot_atom(domain),
        }
}
impl Client {
    /// Bind the updateClient Mutation to this account.
    pub fn update_client(self: &Arc<Self>) -> HarvestUpdate<UpdateClientInput, ClientRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateClient::definition,
            collection: "/clients",
            decode: records::client_record,
            input: PhantomData,
        }
    }
    /// Bind the updateProject Mutation to this account.
    pub fn update_project(self: &Arc<Self>) -> HarvestUpdate<UpdateProjectInput, Project> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateProject::definition,
            collection: "/projects",
            decode: records::project,
            input: PhantomData,
        }
    }
    /// Bind the updateTimeEntry Mutation to this account.
    pub fn update_time_entry(self: &Arc<Self>) -> HarvestUpdate<UpdateTimeEntryInput, TimeEntry> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateTimeEntry::definition,
            collection: "/time_entries",
            decode: records::time_entry,
            input: PhantomData,
        }
    }
    /// Bind the updateUser Mutation to this account.
    pub fn update_user(self: &Arc<Self>) -> HarvestUpdate<UpdateUserInput, UserRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateUser::definition,
            collection: "/users",
            decode: records::user_record,
            input: PhantomData,
        }
    }
    /// Bind the updateContact Mutation to this account.
    pub fn update_contact(self: &Arc<Self>) -> HarvestUpdate<UpdateContactInput, ContactRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateContact::definition,
            collection: "/contacts",
            decode: records::contact_record,
            input: PhantomData,
        }
    }
    /// Bind the updateCompany Mutation to this account.
    pub fn update_company(self: &Arc<Self>) -> HarvestUpdate<UpdateCompanyInput, CompanyRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateCompany::definition,
            collection: "/company",
            decode: records::company_record,
            input: PhantomData,
        }
    }
    /// Bind the updateTask Mutation to this account.
    pub fn update_task(self: &Arc<Self>) -> HarvestUpdate<UpdateTaskInput, TaskRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateTask::definition,
            collection: "/tasks",
            decode: records::task_record,
            input: PhantomData,
        }
    }
    /// Bind the updateInvoice Mutation to this account.
    pub fn update_invoice(self: &Arc<Self>) -> HarvestUpdate<UpdateInvoiceInput, InvoiceRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateInvoice::definition,
            collection: "/invoices",
            decode: records::invoice_record,
            input: PhantomData,
        }
    }
    /// Bind the updateExpense Mutation to this account.
    pub fn update_expense(self: &Arc<Self>) -> HarvestUpdate<UpdateExpenseInput, ExpenseRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateExpense::definition,
            collection: "/expenses",
            decode: records::expense_record,
            input: PhantomData,
        }
    }
    /// Bind the updateEstimate Mutation to this account.
    pub fn update_estimate(self: &Arc<Self>) -> HarvestUpdate<UpdateEstimateInput, EstimateRecord> {
        HarvestUpdate {
            client: self.clone(),
            definition: definitions::UpdateEstimate::definition,
            collection: "/estimates",
            decode: records::estimate_record,
            input: PhantomData,
        }
    }
}

/// Configure the updateClient Step and its updated branch.
pub fn new_update_client_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateClientInput, ClientRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateClientInput, ClientRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateProject Step and its updated branch.
pub fn new_update_project_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateProjectInput, Project>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateProjectInput, Project>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateTimeEntry Step and its updated branch.
pub fn new_update_time_entry_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateTimeEntryInput, TimeEntry>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateTimeEntryInput, TimeEntry>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateUser Step and its updated branch.
pub fn new_update_user_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateUserInput, UserRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateUserInput, UserRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateContact Step and its updated branch.
pub fn new_update_contact_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateContactInput, ContactRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateContactInput, ContactRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateCompany Step and its updated branch.
pub fn new_update_company_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateCompanyInput, CompanyRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateCompanyInput, CompanyRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateTask Step and its updated branch.
pub fn new_update_task_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateTaskInput, TaskRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateTaskInput, TaskRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateInvoice Step and its updated branch.
pub fn new_update_invoice_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateInvoiceInput, InvoiceRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateInvoiceInput, InvoiceRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateExpense Step and its updated branch.
pub fn new_update_expense_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateExpenseInput, ExpenseRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateExpenseInput, ExpenseRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
/// Configure the updateEstimate Step and its updated branch.
pub fn new_update_estimate_step<I>(
    config: MutationStepConfig<I, HarvestUpdate<UpdateEstimateInput, EstimateRecord>>,
) -> Result<MutationStep<I, HarvestUpdate<UpdateEstimateInput, EstimateRecord>>, ValidationError> {
    harvest_mutation_step(config)
}
