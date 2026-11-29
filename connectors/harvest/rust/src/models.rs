// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// GetCompanyInput selects the company for the connected Harvest account.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetCompanyInput {}

/// CompanyRecord contains the account's company settings.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CompanyRecord {
    /// Name is the company name.
    pub name: String,
    /// FullDomain is the Harvest account's domain.
    pub full_domain: String,
    /// IsActive reports whether the company is active.
    pub is_active: bool,
    /// WantsTimestampTimers identifies the account's timer style.
    pub wants_timestamp_timers: bool,
    /// WeeklyCapacitySeconds is the company's weekly capacity in seconds.
    pub weekly_capacity_seconds: i64,
}

/// ListClientsInput selects one cursor-paginated page of Harvest clients.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListClientsInput {
    /// Cursor is the opaque cursor from the previous page; blank starts a listing.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage is the page size, from 1 through 2000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
}

/// ClientRecord is the public identity and editable details of a Harvest client.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ClientRecord {
    /// ID is assigned by Harvest.
    pub id: i64,
    /// Name is the client display name.
    pub name: String,
    /// IsActive reports whether the client is active rather than archived.
    pub is_active: bool,
    /// Address is the optional physical or mailing address.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub address: String,
    /// Currency is the client's ISO currency code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub currency: String,
}

/// ClientPage contains one page of clients and its next cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ClientPage {
    /// Clients are returned in Harvest's creation-date order.
    pub clients: Vec<ClientRecord>,
    /// NextCursor is blank on the final page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// GetClientInput identifies a client by its positive Harvest ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetClientInput {
    /// ID is the client ID in Harvest.
    pub id: i64,
}

/// ListContactsInput selects a page of Harvest client contacts.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListContactsInput {
    /// ClientID optionally restricts results to one client.
    #[serde(skip_serializing_if = "is_zero")]
    pub client_id: i64,
    /// Cursor is the opaque cursor returned by the prior page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage is from 1 to 2000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
}

/// ContactRecord is a Harvest client contact.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ContactRecord {
    /// ID is assigned by Harvest.
    pub id: i64,
    /// ClientID identifies the owning client.
    pub client_id: i64,
    /// FirstName is the contact's given name.
    pub first_name: String,
    /// LastName is the contact's family name.
    pub last_name: String,
    /// Email is the optional contact email.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub email: String,
}

/// ContactPage contains one page of contacts and its next cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ContactPage {
    /// Contacts are the records in this page.
    pub contacts: Vec<ContactRecord>,
    /// NextCursor is blank for the final page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// GetContactInput identifies a Harvest contact.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetContactInput {
    /// Harvest id.
    pub id: i64,
}

/// ListTasksInput selects one cursor-paginated page of tasks.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTasksInput {
    /// Cursor is the opaque cursor returned by the prior page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage is from 1 to 2000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
    /// IsActive optionally filters by active state.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_active: Option<bool>,
}

/// TaskRecord is a Harvest task and its project defaults.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TaskRecord {
    /// ID is assigned by Harvest.
    pub id: i64,
    /// Name is the task label.
    pub name: String,
    /// BillableByDefault is the default billable state.
    pub billable_by_default: bool,
    /// DefaultHourlyRate is the rate in the account currency.
    pub default_hourly_rate: f64,
    /// IsDefault controls automatic assignment to new projects.
    pub is_default: bool,
    /// IsActive reports whether the task is active.
    pub is_active: bool,
}

/// TaskPage contains a task page and cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TaskPage {
    /// Tasks are the records in this page.
    pub tasks: Vec<TaskRecord>,
    /// NextCursor is blank on the final page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// GetTaskInput identifies a task by its Harvest ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskInput {
    /// Harvest id.
    pub id: i64,
}

/// ListInvoicesInput selects one cursor-paginated invoice page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListInvoicesInput {
    /// Cursor is the opaque cursor returned by the prior page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage is from 1 to 2000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
    /// ClientID optionally restricts invoices to one client.
    #[serde(skip_serializing_if = "is_zero")]
    pub client_id: i64,
    /// State optionally selects draft, open, paid, or closed invoices.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state: String,
}

/// InvoiceRecord contains summary fields for a Harvest invoice.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InvoiceRecord {
    /// ID is assigned by Harvest.
    pub id: i64,
    /// ClientID identifies the billed client.
    pub client_id: i64,
    /// Number is the invoice number.
    pub number: String,
    /// Subject is the invoice subject.
    pub subject: String,
    /// State is draft, open, paid, or closed.
    pub state: String,
    /// Amount is the invoice total in its currency.
    pub amount: f64,
    /// DueAmount is the unpaid amount in its currency.
    pub due_amount: f64,
    /// IssueDate is the issue date in YYYY-MM-DD form.
    pub issue_date: String,
    /// DueDate is the due date in YYYY-MM-DD form.
    pub due_date: String,
}

/// InvoicePage contains one invoice page and its next cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InvoicePage {
    /// Invoices are the records in this page.
    pub invoices: Vec<InvoiceRecord>,
    /// NextCursor is blank on the final page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// GetInvoiceInput identifies an invoice by its Harvest ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetInvoiceInput {
    /// Harvest id.
    pub id: i64,
}

/// ListExpensesInput selects one cursor-paginated expense page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListExpensesInput {
    /// Cursor is the opaque cursor returned by the prior page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage is from 1 to 2000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
    /// ProjectID optionally filters by project.
    #[serde(skip_serializing_if = "is_zero")]
    pub project_id: i64,
}

/// ExpenseRecord summarizes a Harvest expense.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ExpenseRecord {
    /// ID is assigned by Harvest.
    pub id: i64,
    /// ProjectID identifies the charged project.
    pub project_id: i64,
    /// CategoryID identifies the expense category.
    pub category_id: i64,
    /// Notes describe the expense.
    pub notes: String,
    /// TotalCost is the cost in the client's currency.
    pub total_cost: f64,
    /// SpentDate is the date the expense occurred.
    pub spent_date: String,
    /// Billable reports whether the expense is billable.
    pub billable: bool,
}

/// ExpensePage contains one expense page and its next cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ExpensePage {
    /// Expenses are the records in this page.
    pub expenses: Vec<ExpenseRecord>,
    /// NextCursor is blank on the final page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// GetExpenseInput identifies an expense by Harvest ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetExpenseInput {
    /// Harvest id.
    pub id: i64,
}

/// ListEstimatesInput selects one cursor-paginated estimate page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListEstimatesInput {
    /// Cursor is the opaque cursor returned by the prior page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage is from 1 to 2000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
    /// ClientID optionally restricts estimates to one client.
    #[serde(skip_serializing_if = "is_zero")]
    pub client_id: i64,
    /// State optionally selects draft, sent, accepted, or declined estimates.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state: String,
}

/// EstimateRecord contains summary fields for a Harvest estimate.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EstimateRecord {
    /// ID is assigned by Harvest.
    pub id: i64,
    /// ClientID identifies the quoted client.
    pub client_id: i64,
    /// Number is the estimate number.
    pub number: String,
    /// Subject is the estimate subject.
    pub subject: String,
    /// State is draft, sent, accepted, or declined.
    pub state: String,
    /// Amount is the estimate total in its currency.
    pub amount: f64,
    /// IssueDate is the issue date in YYYY-MM-DD form.
    pub issue_date: String,
}

/// EstimatePage contains one estimate page and its next cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EstimatePage {
    /// Estimates are the records in this page.
    pub estimates: Vec<EstimateRecord>,
    /// NextCursor is blank on the final page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// GetEstimateInput identifies an estimate by Harvest ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetEstimateInput {
    /// Harvest id.
    pub id: i64,
}

/// ListUsersInput selects one cursor-paginated page of Harvest users.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListUsersInput {
    /// Cursor is the opaque cursor from the previous page; blank starts a listing.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage is the page size, from 1 through 2000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
}

/// UserRecord is a Harvest teammate's identity and active state.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UserRecord {
    /// ID is assigned by Harvest.
    pub id: i64,
    /// FirstName is the user's first name.
    pub first_name: String,
    /// LastName is the user's last name.
    pub last_name: String,
    /// Email is the user's account email address.
    pub email: String,
    /// IsActive reports whether the user is active.
    pub is_active: bool,
}

/// UserPage contains one page of users and its next cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UserPage {
    /// Users are returned in Harvest's creation-date order.
    pub users: Vec<UserRecord>,
    /// NextCursor is blank on the final page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// GetUserInput identifies one Harvest user.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetUserInput {
    /// ID is the positive Harvest user ID.
    pub id: i64,
}

/// GetCurrentUserInput selects the user who owns the connection.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetCurrentUserInput {}

/// ListProjectsInput selects a Harvest project page; Cursor comes from the prior result.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListProjectsInput {
    /// Cursor is the opaque token from the prior page; blank selects the first.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage caps records in one page; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
}

/// Project is a Harvest project identity, name, and active state.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Project {
    /// ID is the provider-assigned resource identity.
    pub id: i64,
    /// Name is the resource display name.
    pub name: String,
    /// IsActive reports whether the project is active.
    pub is_active: bool,
}

/// ProjectPage contains projects and a cursor for the next page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProjectPage {
    /// Projects contains the returned Harvest projects.
    pub projects: Vec<Project>,
    /// NextCursor selects the next page; blank means this was the last page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// TimeEntryActionInput identifies the Harvest timer to stop.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TimeEntryActionInput {
    /// ID is the positive time-entry ID.
    pub id: i64,
}

/// GetTimeEntryInput identifies one Harvest time entry.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTimeEntryInput {
    /// ID is the positive time-entry ID.
    pub id: i64,
}

/// TimeEntryProject in the Harvest connector contract.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TimeEntryProject {
    /// ID is the provider-assigned resource identity.
    pub id: i64,
}

/// TimeEntry is a tracked-time record with its project identity.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TimeEntry {
    /// ID is the provider-assigned resource identity.
    pub id: i64,
    /// Project identifies the time entry's Harvest project.
    pub project: TimeEntryProject,
    /// Hours is the tracked duration in decimal hours.
    pub hours: f64,
    /// SpentDate is the tracked calendar day in YYYY-MM-DD format.
    pub spent_date: String,
}

/// GetProjectInput identifies one Harvest project.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetProjectInput {
    /// ID is the positive Harvest project ID.
    pub id: i64,
}

/// ListTimeEntriesInput selects a Harvest time-entry page; Cursor comes from the prior result.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTimeEntriesInput {
    /// Cursor is the opaque token from the prior page; blank selects the first.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// PerPage caps records in one page; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub per_page: i64,
}

/// TimeEntryPage contains tracked time and a cursor for the next page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TimeEntryPage {
    /// TimeEntries contains the returned Harvest time records.
    pub time_entries: Vec<TimeEntry>,
    /// NextCursor selects the next page; blank means this was the last page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// Identify the selected Harvest client.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteClientInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest client.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedClient {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest project.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteProjectInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest project.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedProject {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest time entry.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteTimeEntryInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest time entry.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedTimeEntry {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest time entry external reference.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedTimeEntryExternalReference {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest user.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteUserInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest user.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedUser {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest contact.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteContactInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest contact.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedContact {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest task.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteTaskInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest task.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedTask {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest invoice.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteInvoiceInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest invoice.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedInvoice {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest expense.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteExpenseInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest expense.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedExpense {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the selected Harvest estimate.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeleteEstimateInput {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Identify the deleted Harvest estimate.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DeletedEstimate {
    /// Positive Harvest resource identifier.
    pub id: i64,
}

/// Set the supplied fields on the selected Harvest client.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateClientInput {
    /// Address replaces the address when supplied; empty clears it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub address: Option<String>,
    /// Currency replaces the ISO 4217 currency when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub currency: Option<String>,
    /// ID is the positive Harvest client ID.
    pub id: i64,
    /// IsActive sets the active or archived state when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_active: Option<bool>,
    /// Name replaces the display name when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
}

/// Set the supplied fields on the selected Harvest project.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateProjectInput {
    /// Code replaces the project code when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub code: Option<String>,
    /// ID is the positive Harvest project ID.
    pub id: i64,
    /// IsActive sets whether the project is active or archived.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_active: Option<bool>,
    /// Name replaces the project name when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// Notes replace project notes when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub notes: Option<String>,
}

/// Set the supplied fields on the selected Harvest time entry.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTimeEntryInput {
    /// Hours replaces the decimal duration when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub hours: Option<f64>,
    /// ID is the positive time-entry ID.
    pub id: i64,
    /// Notes replace the text when supplied; empty clears it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub notes: Option<String>,
    /// ProjectID replaces the project when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub project_id: Option<i64>,
    /// SpentDate replaces the YYYY-MM-DD calendar date when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub spent_date: Option<String>,
    /// TaskID replaces the task when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub task_id: Option<i64>,
}

/// Set the supplied fields on the selected Harvest user.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateUserInput {
    /// FirstName replaces the first name when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub first_name: Option<String>,
    /// ID is the positive Harvest user ID.
    pub id: i64,
    /// IsActive archives or restores the user when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_active: Option<bool>,
    /// IsContractor sets contractor status when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_contractor: Option<bool>,
    /// LastName replaces the last name when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub last_name: Option<String>,
}

/// Set the supplied fields on the selected Harvest contact.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateContactInput {
    /// Email replaces the email when supplied; blank clears it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub email: Option<String>,
    /// FirstName replaces the given name when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub first_name: Option<String>,
    /// ID is the positive contact ID.
    pub id: i64,
    /// LastName replaces the family name when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub last_name: Option<String>,
}

/// Set the supplied fields on the selected Harvest company.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateCompanyInput {
    /// WantsTimestampTimers selects start-and-end tracking when true, or duration tracking when false.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub wants_timestamp_timers: Option<bool>,
    /// WeeklyCapacitySeconds is the positive number of working seconds per week.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub weekly_capacity_seconds: Option<i64>,
}

/// Set the supplied fields on the selected Harvest task.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTaskInput {
    /// BillableByDefault replaces the default billable state.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub billable_by_default: Option<bool>,
    /// DefaultHourlyRate replaces the nonnegative rate in the account currency.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub default_hourly_rate: Option<f64>,
    /// ID is the positive Harvest task ID.
    pub id: i64,
    /// IsActive archives or restores the task.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_active: Option<bool>,
    /// IsDefault replaces the automatic assignment setting.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_default: Option<bool>,
    /// Name replaces the task label when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
}

/// Set the supplied fields on the selected Harvest invoice.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateInvoiceInput {
    /// DueDate replaces the due date as an ISO calendar date.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub due_date: Option<String>,
    /// ID is the positive Harvest invoice ID.
    pub id: i64,
    /// Notes replaces the notes when supplied; blank clears them.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub notes: Option<String>,
    /// Number replaces the invoice number when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub number: Option<String>,
    /// PaymentTerm replaces the payment term.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub payment_term: Option<String>,
    /// Subject replaces the subject when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub subject: Option<String>,
}

/// Set the supplied fields on the selected Harvest expense.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateExpenseInput {
    /// Billable replaces whether the expense is billed.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub billable: Option<bool>,
    /// ID is the positive Harvest expense ID.
    pub id: i64,
    /// Notes replaces the description; blank clears it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub notes: Option<String>,
    /// SpentDate replaces the occurrence date in ISO form.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub spent_date: Option<String>,
    /// TotalCost replaces the positive cost in client currency.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub total_cost: Option<f64>,
}

/// Set the supplied fields on the selected Harvest estimate.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateEstimateInput {
    /// ID is the positive Harvest estimate ID.
    pub id: i64,
    /// Notes replaces the notes when supplied; blank clears them.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub notes: Option<String>,
    /// Number replaces the estimate number when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub number: Option<String>,
    /// Subject replaces the subject when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub subject: Option<String>,
}

/// CreateClientInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateClientInput {
    /// New client's nonempty display name.
    pub name: String,
    /// Omit the active state to use the Harvest default.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_active: Option<bool>,
    /// Optional physical or mailing address.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub address: String,
    /// Optional ISO 4217 currency code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub currency: String,
}

/// CreateContactInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateContactInput {
    /// Positive owner client ID.
    pub client_id: i64,
    /// Contact's given name.
    pub first_name: String,
    /// Contact's family name.
    pub last_name: String,
    /// Optional email address.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub email: String,
}

/// CreateEstimateInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateEstimateInput {
    /// Identifies the quoted client.
    pub client_id: i64,
    /// Sets the estimate number; blank lets Harvest assign one.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub number: String,
    /// Estimate subject.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub subject: String,
    /// Notes appear on the estimate.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
    /// Quoted items.
    pub line_items: Vec<EstimateLineItemInput>,
}

/// CreateExpenseInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateExpenseInput {
    /// Identifies the project charged.
    pub project_id: i64,
    /// Identifies the expense category.
    pub category_id: i64,
    /// ISO date when the expense occurred.
    pub spent_date: String,
    /// Positive amount in the client's currency.
    pub total_cost: f64,
    /// Notes describe the expense.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
    /// Sets whether the expense is billed to the client.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub billable: Option<bool>,
}

/// CreateInvoiceInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateInvoiceInput {
    /// Identifies the billed client.
    pub client_id: i64,
    /// Sets the invoice number; blank lets Harvest assign one.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub number: String,
    /// Invoice subject.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub subject: String,
    /// Notes appear on the invoice.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
    /// ISO calendar date. Leave blank to use the payment term.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub due_date: String,
    /// One of Harvest's supported terms; blank uses its default.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub payment_term: String,
    /// Items to bill.
    pub line_items: Vec<InvoiceLineItemInput>,
}

/// CreateProjectInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateProjectInput {
    /// Identifies the owning Harvest client.
    pub client_id: i64,
    /// Nonempty project name.
    pub name: String,
    /// Selects whether work can be invoiced.
    pub is_billable: bool,
    /// Project, Tasks, People, or none.
    pub bill_by: String,
    /// Project, project_cost, task, task_fees, person, or none.
    pub budget_by: String,
    /// Optional project code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub code: String,
    /// Optional project notes.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
}

/// CreateTaskInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTaskInput {
    /// Task label.
    pub name: String,
    /// Sets the billable state for new projects.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub billable_by_default: Option<bool>,
    /// Sets a nonnegative rate in the account currency.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub default_hourly_rate: Option<f64>,
    /// Adds this task to new projects.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_default: Option<bool>,
    /// Selects active or archived state.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_active: Option<bool>,
}

/// CreateTimeEntryByDurationInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTimeEntryByDurationInput {
    /// Identifies the project.
    pub project_id: i64,
    /// Identifies a task assigned to that project.
    pub task_id: i64,
    /// ISO calendar date YYYY-MM-DD.
    pub spent_date: String,
    /// Duration of the completed entry in positive decimal hours.
    pub hours: f64,
    /// Optional text attached to the entry.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
}

/// CreateTimeEntryByStartEndInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTimeEntryByStartEndInput {
    /// Identifies the project.
    pub project_id: i64,
    /// Identifies a task assigned to that project.
    pub task_id: i64,
    /// ISO calendar date YYYY-MM-DD.
    pub spent_date: String,
    /// Local 24-hour HH:MM time.
    pub started_time: String,
    /// Local end time in 24-hour HH:MM format, after the start time.
    pub ended_time: String,
    /// Optional text attached to the entry.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
}

/// CreateUserInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateUserInput {
    /// Invited user's first name.
    pub first_name: String,
    /// Invited user's last name.
    pub last_name: String,
    /// Invited user's email address.
    pub email: String,
    /// Marks the teammate as a contractor.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_contractor: Option<bool>,
}

/// InvoiceLineItemInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InvoiceLineItemInput {
    /// Configured Harvest invoice item category.
    pub kind: String,
    /// Describes the billed work or item.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Positive item count or duration.
    pub quantity: f64,
    /// Nonnegative amount in the invoice currency.
    pub unit_price: f64,
    /// Taxed applies the invoice's first tax percentage.
    pub taxed: bool,
}

/// EstimateLineItemInput contains the fields for the Harvest creation request.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EstimateLineItemInput {
    /// Configured Harvest estimate item category.
    pub kind: String,
    /// Describes the quoted work.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Positive item count or duration.
    pub quantity: f64,
    /// Nonnegative amount in the estimate currency.
    pub unit_price: f64,
    /// Taxed applies the estimate's first tax percentage.
    pub taxed: bool,
}
