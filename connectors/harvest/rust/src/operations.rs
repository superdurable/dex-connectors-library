// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions as definitions, models::*,
    provider_fields::BalanceFields as Fields, records,
};
use dex_connectors_sdk::{
    self as sdk, Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// One manifest-defined Harvest query with a typed input and result.
pub struct HarvestQuery<I, O> {
    client: Arc<Client>,
    definition: fn() -> QueryDefinition,
    path: fn(&I) -> Option<String>,
    decode: fn(Fields) -> Option<O>,
    success: &'static str,
    has_not_found: bool,
}
impl<I, O: sdk::dex_sdk::Value + Clone + Default> Query for HarvestQuery<I, O> {
    type Input = I;
    type Output = O;
    fn definition(&self) -> QueryDefinition {
        (self.definition)()
    }
    fn invoke(&self, call: &Call<'_>, input: &I) -> QueryAttempt<O> {
        let operation = self.definition().operation.operation_id;
        let fail = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(Failure::new(kind, "harvest", &operation, message)),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(Failure::new(kind, "harvest", &operation, message), delay)
        };
        let Some(path) = (self.path)(input) else {
            return fail(
                "defect",
                FailureKind::Validation,
                "Invalid Harvest query input",
            );
        };
        let key = match self.client.credentials.resolve(call) {
            Ok(key) if providerhttp::is_header_safe_credential(key.reveal()) => key,
            _ => {
                return fail(
                    "defect",
                    FailureKind::Authentication,
                    "Harvest credentials are invalid",
                );
            }
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}{path}", self.client.config.base_url),
        )
        .header("Accept", "application/json")
        .header("Authorization", format!("Bearer {}", key.reveal()))
        .header("Harvest-Account-Id", &self.client.config.account_id)
        .header("User-Agent", "superdurable-harvest-connector");
        let mut response = match self.client.http.send_traced(&request) {
            Ok(r) => r,
            Err(_) => return retry(FailureKind::Availability, "Harvest request failed", 0.0),
        };
        match response.status() {
            200 => {}
            status @ (408 | 409 | 429 | 500..) => {
                let delay = providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                );
                let kind = if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                };
                return retry(kind, "Harvest temporarily unavailable", delay);
            }
            404 if self.has_not_found => {
                return fail(
                    "notFound",
                    FailureKind::NotFound,
                    "Harvest record was not found",
                );
            }
            status => {
                return fail(
                    "providerRejected",
                    match status {
                        401 => FailureKind::Authentication,
                        403 => FailureKind::Authorization,
                        _ => FailureKind::ProviderRejection,
                    },
                    "Harvest rejected the request",
                );
            }
        }
        let body = match providerhttp::read_bounded_body(
            &mut response,
            self.client.config.max_response_bytes,
        ) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return fail(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Harvest response exceeded the byte limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Harvest response was interrupted",
                    0.0,
                );
            }
        };
        match serde_json::from_str(&String::from_utf8_lossy(&body))
            .ok()
            .and_then(self.decode)
        {
            Some(value) => QueryAttempt::branch(self.success, value, Receipt::default(), None),
            None => fail(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Harvest response",
            ),
        }
    }
}

fn page_path(collection: &str, cursor: &str, per_page: i64) -> Option<String> {
    if !(0..=2000).contains(&per_page) || (!cursor.is_empty() && !records::valid_cursor(cursor)) {
        return None;
    }
    let size = if per_page == 0 { 100 } else { per_page };
    let cursor = if cursor.is_empty() {
        String::new()
    } else {
        format!("cursor={cursor}&")
    };
    Some(format!("/{collection}?{cursor}per_page={size}"))
}
impl Client {
    /// Bind the listProjects read to this Harvest account.
    pub fn list_projects(self: &Arc<Self>) -> HarvestQuery<ListProjectsInput, ProjectPage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListProjects::definition,
            path: list_projects_path,
            decode: records::project_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the listTimeEntries read to this Harvest account.
    pub fn list_time_entries(
        self: &Arc<Self>,
    ) -> HarvestQuery<ListTimeEntriesInput, TimeEntryPage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListTimeEntries::definition,
            path: list_time_entries_path,
            decode: records::time_entry_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the listClients read to this Harvest account.
    pub fn list_clients(self: &Arc<Self>) -> HarvestQuery<ListClientsInput, ClientPage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListClients::definition,
            path: list_clients_path,
            decode: records::client_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the getClient read to this Harvest account.
    pub fn get_client(self: &Arc<Self>) -> HarvestQuery<GetClientInput, ClientRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetClient::definition,
            path: |input| (input.id > 0).then(|| format!("/clients/{}", input.id)),
            decode: records::client_record,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the getProject read to this Harvest account.
    pub fn get_project(self: &Arc<Self>) -> HarvestQuery<GetProjectInput, Project> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetProject::definition,
            path: |input| (input.id > 0).then(|| format!("/projects/{}", input.id)),
            decode: records::project,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the getTimeEntry read to this Harvest account.
    pub fn get_time_entry(self: &Arc<Self>) -> HarvestQuery<GetTimeEntryInput, TimeEntry> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetTimeEntry::definition,
            path: |input| (input.id > 0).then(|| format!("/time_entries/{}", input.id)),
            decode: records::time_entry,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the listUsers read to this Harvest account.
    pub fn list_users(self: &Arc<Self>) -> HarvestQuery<ListUsersInput, UserPage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListUsers::definition,
            path: list_users_path,
            decode: records::user_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the getUser read to this Harvest account.
    pub fn get_user(self: &Arc<Self>) -> HarvestQuery<GetUserInput, UserRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetUser::definition,
            path: |input| (input.id > 0).then(|| format!("/users/{}", input.id)),
            decode: records::user_record,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the getCurrentUser read to this Harvest account.
    pub fn get_current_user(self: &Arc<Self>) -> HarvestQuery<GetCurrentUserInput, UserRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetCurrentUser::definition,
            path: |_| Some("/users/me".into()),
            decode: records::user_record,
            success: "found",
            has_not_found: false,
        }
    }
    /// Bind the listContacts read to this Harvest account.
    pub fn list_contacts(self: &Arc<Self>) -> HarvestQuery<ListContactsInput, ContactPage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListContacts::definition,
            path: list_contacts_path,
            decode: records::contact_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the getContact read to this Harvest account.
    pub fn get_contact(self: &Arc<Self>) -> HarvestQuery<GetContactInput, ContactRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetContact::definition,
            path: |input| (input.id > 0).then(|| format!("/contacts/{}", input.id)),
            decode: records::contact_record,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the getCompany read to this Harvest account.
    pub fn get_company(self: &Arc<Self>) -> HarvestQuery<GetCompanyInput, CompanyRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetCompany::definition,
            path: |_| Some("/company".into()),
            decode: records::company_record,
            success: "found",
            has_not_found: false,
        }
    }
    /// Bind the listTasks read to this Harvest account.
    pub fn list_tasks(self: &Arc<Self>) -> HarvestQuery<ListTasksInput, TaskPage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListTasks::definition,
            path: list_tasks_path,
            decode: records::task_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the getTask read to this Harvest account.
    pub fn get_task(self: &Arc<Self>) -> HarvestQuery<GetTaskInput, TaskRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetTask::definition,
            path: |input| (input.id > 0).then(|| format!("/tasks/{}", input.id)),
            decode: records::task_record,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the listInvoices read to this Harvest account.
    pub fn list_invoices(self: &Arc<Self>) -> HarvestQuery<ListInvoicesInput, InvoicePage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListInvoices::definition,
            path: list_invoices_path,
            decode: records::invoice_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the getInvoice read to this Harvest account.
    pub fn get_invoice(self: &Arc<Self>) -> HarvestQuery<GetInvoiceInput, InvoiceRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetInvoice::definition,
            path: |input| (input.id > 0).then(|| format!("/invoices/{}", input.id)),
            decode: records::invoice_record,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the listExpenses read to this Harvest account.
    pub fn list_expenses(self: &Arc<Self>) -> HarvestQuery<ListExpensesInput, ExpensePage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListExpenses::definition,
            path: list_expenses_path,
            decode: records::expense_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the getExpense read to this Harvest account.
    pub fn get_expense(self: &Arc<Self>) -> HarvestQuery<GetExpenseInput, ExpenseRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetExpense::definition,
            path: |input| (input.id > 0).then(|| format!("/expenses/{}", input.id)),
            decode: records::expense_record,
            success: "found",
            has_not_found: true,
        }
    }
    /// Bind the listEstimates read to this Harvest account.
    pub fn list_estimates(self: &Arc<Self>) -> HarvestQuery<ListEstimatesInput, EstimatePage> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::ListEstimates::definition,
            path: list_estimates_path,
            decode: records::estimate_page,
            success: "listed",
            has_not_found: false,
        }
    }
    /// Bind the getEstimate read to this Harvest account.
    pub fn get_estimate(self: &Arc<Self>) -> HarvestQuery<GetEstimateInput, EstimateRecord> {
        HarvestQuery {
            client: self.clone(),
            definition: definitions::GetEstimate::definition,
            path: |input| (input.id > 0).then(|| format!("/estimates/{}", input.id)),
            decode: records::estimate_record,
            success: "found",
            has_not_found: true,
        }
    }
}
fn list_projects_path(input: &ListProjectsInput) -> Option<String> {
    page_path("projects", &input.cursor, input.per_page)
}
/// Build the operation-specific listProjects Query Step with manifest defaults.
pub fn new_list_projects_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListProjectsInput, ProjectPage>>,
) -> Result<QueryStep<I, HarvestQuery<ListProjectsInput, ProjectPage>>, ValidationError> {
    harvest_step(config)
}
fn list_time_entries_path(input: &ListTimeEntriesInput) -> Option<String> {
    page_path("time_entries", &input.cursor, input.per_page)
}
/// Build the operation-specific listTimeEntries Query Step with manifest defaults.
pub fn new_list_time_entries_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListTimeEntriesInput, TimeEntryPage>>,
) -> Result<QueryStep<I, HarvestQuery<ListTimeEntriesInput, TimeEntryPage>>, ValidationError> {
    harvest_step(config)
}
fn list_clients_path(input: &ListClientsInput) -> Option<String> {
    page_path("clients", &input.cursor, input.per_page)
}
/// Build the operation-specific listClients Query Step with manifest defaults.
pub fn new_list_clients_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListClientsInput, ClientPage>>,
) -> Result<QueryStep<I, HarvestQuery<ListClientsInput, ClientPage>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getClient Query Step with manifest defaults.
pub fn new_get_client_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetClientInput, ClientRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetClientInput, ClientRecord>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getProject Query Step with manifest defaults.
pub fn new_get_project_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetProjectInput, Project>>,
) -> Result<QueryStep<I, HarvestQuery<GetProjectInput, Project>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getTimeEntry Query Step with manifest defaults.
pub fn new_get_time_entry_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetTimeEntryInput, TimeEntry>>,
) -> Result<QueryStep<I, HarvestQuery<GetTimeEntryInput, TimeEntry>>, ValidationError> {
    harvest_step(config)
}
fn list_users_path(input: &ListUsersInput) -> Option<String> {
    page_path("users", &input.cursor, input.per_page)
}
/// Build the operation-specific listUsers Query Step with manifest defaults.
pub fn new_list_users_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListUsersInput, UserPage>>,
) -> Result<QueryStep<I, HarvestQuery<ListUsersInput, UserPage>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getUser Query Step with manifest defaults.
pub fn new_get_user_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetUserInput, UserRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetUserInput, UserRecord>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getCurrentUser Query Step with manifest defaults.
pub fn new_get_current_user_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetCurrentUserInput, UserRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetCurrentUserInput, UserRecord>>, ValidationError> {
    harvest_step(config)
}
fn list_contacts_path(input: &ListContactsInput) -> Option<String> {
    let mut path = page_path("contacts", &input.cursor, input.per_page)?;
    if input.client_id < 0 {
        return None;
    }
    if input.client_id > 0 {
        path.push_str(&format!("&client_id={}", input.client_id));
    }
    Some(path)
}
/// Build the operation-specific listContacts Query Step with manifest defaults.
pub fn new_list_contacts_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListContactsInput, ContactPage>>,
) -> Result<QueryStep<I, HarvestQuery<ListContactsInput, ContactPage>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getContact Query Step with manifest defaults.
pub fn new_get_contact_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetContactInput, ContactRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetContactInput, ContactRecord>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getCompany Query Step with manifest defaults.
pub fn new_get_company_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetCompanyInput, CompanyRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetCompanyInput, CompanyRecord>>, ValidationError> {
    harvest_step(config)
}
fn list_tasks_path(input: &ListTasksInput) -> Option<String> {
    let mut path = page_path("tasks", &input.cursor, input.per_page)?;
    if let Some(active) = input.is_active {
        path.push_str(&format!("&is_active={active}"));
    }
    Some(path)
}
/// Build the operation-specific listTasks Query Step with manifest defaults.
pub fn new_list_tasks_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListTasksInput, TaskPage>>,
) -> Result<QueryStep<I, HarvestQuery<ListTasksInput, TaskPage>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getTask Query Step with manifest defaults.
pub fn new_get_task_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetTaskInput, TaskRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetTaskInput, TaskRecord>>, ValidationError> {
    harvest_step(config)
}
fn list_invoices_path(input: &ListInvoicesInput) -> Option<String> {
    let mut path = page_path("invoices", &input.cursor, input.per_page)?;
    if input.client_id < 0 {
        return None;
    }
    if input.client_id > 0 {
        path.push_str(&format!("&client_id={}", input.client_id));
    }
    if !input.state.is_empty() {
        if !records::invoice_state(&input.state) {
            return None;
        }
        path.push_str("&state=");
        path.push_str(&input.state);
    }
    Some(path)
}
/// Build the operation-specific listInvoices Query Step with manifest defaults.
pub fn new_list_invoices_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListInvoicesInput, InvoicePage>>,
) -> Result<QueryStep<I, HarvestQuery<ListInvoicesInput, InvoicePage>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getInvoice Query Step with manifest defaults.
pub fn new_get_invoice_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetInvoiceInput, InvoiceRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetInvoiceInput, InvoiceRecord>>, ValidationError> {
    harvest_step(config)
}
fn list_expenses_path(input: &ListExpensesInput) -> Option<String> {
    let mut path = page_path("expenses", &input.cursor, input.per_page)?;
    if input.project_id < 0 {
        return None;
    }
    if input.project_id > 0 {
        path.push_str(&format!("&project_id={}", input.project_id));
    }
    Some(path)
}
/// Build the operation-specific listExpenses Query Step with manifest defaults.
pub fn new_list_expenses_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListExpensesInput, ExpensePage>>,
) -> Result<QueryStep<I, HarvestQuery<ListExpensesInput, ExpensePage>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getExpense Query Step with manifest defaults.
pub fn new_get_expense_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetExpenseInput, ExpenseRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetExpenseInput, ExpenseRecord>>, ValidationError> {
    harvest_step(config)
}
fn list_estimates_path(input: &ListEstimatesInput) -> Option<String> {
    let mut path = page_path("estimates", &input.cursor, input.per_page)?;
    if input.client_id < 0 {
        return None;
    }
    if input.client_id > 0 {
        path.push_str(&format!("&client_id={}", input.client_id));
    }
    if !input.state.is_empty() {
        if !records::estimate_state(&input.state) {
            return None;
        }
        path.push_str("&state=");
        path.push_str(&input.state);
    }
    Some(path)
}
/// Build the operation-specific listEstimates Query Step with manifest defaults.
pub fn new_list_estimates_step<I>(
    config: QueryStepConfig<I, HarvestQuery<ListEstimatesInput, EstimatePage>>,
) -> Result<QueryStep<I, HarvestQuery<ListEstimatesInput, EstimatePage>>, ValidationError> {
    harvest_step(config)
}
/// Build the operation-specific getEstimate Query Step with manifest defaults.
pub fn new_get_estimate_step<I>(
    config: QueryStepConfig<I, HarvestQuery<GetEstimateInput, EstimateRecord>>,
) -> Result<QueryStep<I, HarvestQuery<GetEstimateInput, EstimateRecord>>, ValidationError> {
    harvest_step(config)
}

fn harvest_step<I, Q: Query>(
    config: QueryStepConfig<I, Q>,
) -> Result<QueryStep<I, Q>, ValidationError> {
    if config.connection.provider != "harvest" {
        return Err(ValidationError::new("Harvest connection provider differs"));
    }
    QueryStep::new(config)
}
