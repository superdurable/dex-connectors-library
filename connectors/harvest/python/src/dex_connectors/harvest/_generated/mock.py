# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ClientPage, ClientRecord, CompanyRecord, ContactPage, ContactRecord, CreateClientInput, CreateContactInput, CreateEstimateInput, CreateExpenseInput, CreateInvoiceInput, CreateProjectInput, CreateTaskInput, CreateTimeEntryByDurationInput, CreateTimeEntryByStartEndInput, CreateUserInput, DeleteClientInput, DeleteContactInput, DeleteEstimateInput, DeleteExpenseInput, DeleteInvoiceInput, DeleteProjectInput, DeleteTaskInput, DeleteTimeEntryInput, DeleteUserInput, DeletedClient, DeletedContact, DeletedEstimate, DeletedExpense, DeletedInvoice, DeletedProject, DeletedTask, DeletedTimeEntry, DeletedTimeEntryExternalReference, DeletedUser, EstimateLineItemInput, EstimatePage, EstimateRecord, ExpensePage, ExpenseRecord, GetClientInput, GetCompanyInput, GetContactInput, GetCurrentUserInput, GetEstimateInput, GetExpenseInput, GetInvoiceInput, GetProjectInput, GetTaskInput, GetTimeEntryInput, GetUserInput, InvoiceLineItemInput, InvoicePage, InvoiceRecord, ListClientsInput, ListContactsInput, ListEstimatesInput, ListExpensesInput, ListInvoicesInput, ListProjectsInput, ListTasksInput, ListTimeEntriesInput, ListUsersInput, Project, ProjectPage, TaskPage, TaskRecord, TimeEntry, TimeEntryActionInput, TimeEntryPage, TimeEntryProject, UpdateClientInput, UpdateCompanyInput, UpdateContactInput, UpdateEstimateInput, UpdateExpenseInput, UpdateInvoiceInput, UpdateProjectInput, UpdateTaskInput, UpdateTimeEntryInput, UpdateUserInput, UserPage, UserRecord
from .definitions import CONNECTOR_ID, CREATED, CREATE_CLIENT_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_ESTIMATE_DEFINITION, CREATE_EXPENSE_DEFINITION, CREATE_INVOICE_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_TASK_DEFINITION, CREATE_TIME_ENTRY_BY_DURATION_DEFINITION, CREATE_TIME_ENTRY_BY_START_END_DEFINITION, CREATE_USER_DEFINITION, DEFECT, DELETED, DELETE_CLIENT_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_ESTIMATE_DEFINITION, DELETE_EXPENSE_DEFINITION, DELETE_INVOICE_DEFINITION, DELETE_PROJECT_DEFINITION, DELETE_TASK_DEFINITION, DELETE_TIME_ENTRY_DEFINITION, DELETE_TIME_ENTRY_EXTERNAL_REFERENCE_DEFINITION, DELETE_USER_DEFINITION, FOUND, GET_CLIENT_DEFINITION, GET_COMPANY_DEFINITION, GET_CONTACT_DEFINITION, GET_CURRENT_USER_DEFINITION, GET_ESTIMATE_DEFINITION, GET_EXPENSE_DEFINITION, GET_INVOICE_DEFINITION, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, GET_TIME_ENTRY_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CLIENTS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_ESTIMATES_DEFINITION, LIST_EXPENSES_DEFINITION, LIST_INVOICES_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, LIST_TIME_ENTRIES_DEFINITION, LIST_USERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, STOPPED, STOP_TIME_ENTRY_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CLIENT_DEFINITION, UPDATE_COMPANY_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_ESTIMATE_DEFINITION, UPDATE_EXPENSE_DEFINITION, UPDATE_INVOICE_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_TASK_DEFINITION, UPDATE_TIME_ENTRY_DEFINITION, UPDATE_USER_DEFINITION

def get_company_found(value: CompanyRecord, failure: Failure | None = None) -> Case[CompanyRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_company_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_company_provider_rejected(value: CompanyRecord, failure: Failure | None = None) -> Case[CompanyRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_company_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_company_invalid_response(value: CompanyRecord, failure: Failure | None = None) -> Case[CompanyRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_company_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_company_defect(value: CompanyRecord, failure: Failure | None = None) -> Case[CompanyRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_company_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_company_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_company_default_answer() -> Case[CompanyRecord]:
    return Case.branch_result(FOUND, CompanyRecord(name='Meridian', full_domain='meridian.harvestapp.com', is_active=True, wants_timestamp_timers=False, weekly_capacity_seconds=144000))

setattr(get_company_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_clients_listed(value: ClientPage, failure: Failure | None = None) -> Case[ClientPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_clients_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_clients_provider_rejected(value: ClientPage, failure: Failure | None = None) -> Case[ClientPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_clients_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_clients_invalid_response(value: ClientPage, failure: Failure | None = None) -> Case[ClientPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_clients_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_clients_defect(value: ClientPage, failure: Failure | None = None) -> Case[ClientPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_clients_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_clients_retry(failure: Failure, after_seconds: float = 0) -> Case[ClientPage]:
    return Case.retry(failure, after_seconds)

setattr(list_clients_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_clients_default_answer() -> Case[ClientPage]:
    return Case.branch_result(LISTED, ClientPage(clients=(ClientRecord(id=2001, name='Meridian', is_active=True),)))

setattr(list_clients_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_client_found(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_client_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_client_not_found(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_client_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_client_provider_rejected(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_client_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_client_invalid_response(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_client_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_client_defect(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_client_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_client_retry(failure: Failure, after_seconds: float = 0) -> Case[ClientRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_client_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_client_default_answer() -> Case[ClientRecord]:
    return Case.branch_result(FOUND, ClientRecord(id=2001, name='Meridian', is_active=True))

setattr(get_client_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_contacts_listed(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_contacts_provider_rejected(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_contacts_invalid_response(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_contacts_defect(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_contacts_default_answer() -> Case[ContactPage]:
    return Case.branch_result(LISTED, ContactPage(contacts=(ContactRecord(id=7001, client_id=2001, first_name='Ada', last_name='Lee', email='ada@example.com'),)))

setattr(list_contacts_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_contact_found(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_contact_not_found(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_contact_provider_rejected(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_contact_invalid_response(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_contact_defect(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_contact_default_answer() -> Case[ContactRecord]:
    return Case.branch_result(FOUND, ContactRecord(id=7001, client_id=2001, first_name='Ada', last_name='Lee', email='ada@example.com'))

setattr(get_contact_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_tasks_listed(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tasks_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_tasks_provider_rejected(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tasks_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_tasks_invalid_response(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tasks_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_tasks_defect(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tasks_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tasks_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_tasks_default_answer() -> Case[TaskPage]:
    return Case.branch_result(LISTED, TaskPage(tasks=(TaskRecord(id=8001, name='Planning', is_active=True),)))

setattr(list_tasks_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_task_found(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_task_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_task_not_found(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_task_provider_rejected(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_task_invalid_response(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_task_defect(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_task_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_task_default_answer() -> Case[TaskRecord]:
    return Case.branch_result(FOUND, TaskRecord(id=8001, name='Planning', is_active=True))

setattr(get_task_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_invoices_listed(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_invoices_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_invoices_provider_rejected(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_invoices_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_invoices_invalid_response(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_invoices_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_invoices_defect(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_invoices_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_invoices_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoicePage]:
    return Case.retry(failure, after_seconds)

setattr(list_invoices_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_invoices_default_answer() -> Case[InvoicePage]:
    return Case.branch_result(LISTED, InvoicePage(invoices=(InvoiceRecord(id=9001, client_id=2001, number='INV-1001', subject='Planning', state='draft', amount=100),)))

setattr(list_invoices_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_invoice_found(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_invoice_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_invoice_not_found(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_invoice_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_invoice_provider_rejected(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_invoice_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_invoice_invalid_response(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_invoice_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_invoice_defect(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_invoice_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_invoice_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_invoice_default_answer() -> Case[InvoiceRecord]:
    return Case.branch_result(FOUND, InvoiceRecord(id=9001, client_id=2001, number='INV-1001', subject='Planning', state='draft', amount=100))

setattr(get_invoice_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_expenses_listed(value: ExpensePage, failure: Failure | None = None) -> Case[ExpensePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_expenses_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_expenses_provider_rejected(value: ExpensePage, failure: Failure | None = None) -> Case[ExpensePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_expenses_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_expenses_invalid_response(value: ExpensePage, failure: Failure | None = None) -> Case[ExpensePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_expenses_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_expenses_defect(value: ExpensePage, failure: Failure | None = None) -> Case[ExpensePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_expenses_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_expenses_retry(failure: Failure, after_seconds: float = 0) -> Case[ExpensePage]:
    return Case.retry(failure, after_seconds)

setattr(list_expenses_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_expenses_default_answer() -> Case[ExpensePage]:
    return Case.branch_result(LISTED, ExpensePage(expenses=(ExpenseRecord(id=10001, project_id=3001, category_id=11001, notes='Team lunch', total_cost=45, spent_date='2026-11-01', billable=True),)))

setattr(list_expenses_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_expense_found(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_expense_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_expense_not_found(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_expense_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_expense_provider_rejected(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_expense_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_expense_invalid_response(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_expense_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_expense_defect(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_expense_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_expense_retry(failure: Failure, after_seconds: float = 0) -> Case[ExpenseRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_expense_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_expense_default_answer() -> Case[ExpenseRecord]:
    return Case.branch_result(FOUND, ExpenseRecord(id=10001, project_id=3001, category_id=11001, notes='Team lunch', total_cost=45, spent_date='2026-11-01', billable=True))

setattr(get_expense_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_estimates_listed(value: EstimatePage, failure: Failure | None = None) -> Case[EstimatePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_estimates_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_estimates_provider_rejected(value: EstimatePage, failure: Failure | None = None) -> Case[EstimatePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_estimates_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_estimates_invalid_response(value: EstimatePage, failure: Failure | None = None) -> Case[EstimatePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_estimates_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_estimates_defect(value: EstimatePage, failure: Failure | None = None) -> Case[EstimatePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_estimates_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_estimates_retry(failure: Failure, after_seconds: float = 0) -> Case[EstimatePage]:
    return Case.retry(failure, after_seconds)

setattr(list_estimates_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_estimates_default_answer() -> Case[EstimatePage]:
    return Case.branch_result(LISTED, EstimatePage(estimates=(EstimateRecord(id=12001, client_id=2001, number='EST-1001', subject='Planning', state='draft', amount=100),)))

setattr(list_estimates_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_estimate_found(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_estimate_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_estimate_not_found(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_estimate_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_estimate_provider_rejected(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_estimate_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_estimate_invalid_response(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_estimate_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_estimate_defect(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_estimate_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_estimate_retry(failure: Failure, after_seconds: float = 0) -> Case[EstimateRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_estimate_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_estimate_default_answer() -> Case[EstimateRecord]:
    return Case.branch_result(FOUND, EstimateRecord(id=12001, client_id=2001, number='EST-1001', subject='Planning', state='draft', amount=100))

setattr(get_estimate_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_users_listed(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_users_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_users_provider_rejected(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_users_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_users_invalid_response(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_users_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_users_defect(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_users_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_users_retry(failure: Failure, after_seconds: float = 0) -> Case[UserPage]:
    return Case.retry(failure, after_seconds)

setattr(list_users_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_users_default_answer() -> Case[UserPage]:
    return Case.branch_result(LISTED, UserPage(users=(UserRecord(id=6001, first_name='Ada', last_name='Lee', email='ada@example.com', is_active=True),)))

setattr(list_users_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_user_found(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_user_not_found(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_user_provider_rejected(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_user_invalid_response(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_user_defect(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_user_default_answer() -> Case[UserRecord]:
    return Case.branch_result(FOUND, UserRecord(id=6001, first_name='Ada', last_name='Lee', email='ada@example.com', is_active=True))

setattr(get_user_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_current_user_found(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_current_user_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_current_user_provider_rejected(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_current_user_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_current_user_invalid_response(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_current_user_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_current_user_defect(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_current_user_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_current_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_current_user_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_current_user_default_answer() -> Case[UserRecord]:
    return Case.branch_result(FOUND, UserRecord(id=6001, first_name='Ada', last_name='Lee', email='ada@example.com', is_active=True))

setattr(get_current_user_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_projects_listed(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_projects_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_projects_provider_rejected(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_projects_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_projects_invalid_response(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_projects_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_projects_defect(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_projects_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectPage]:
    return Case.retry(failure, after_seconds)

setattr(list_projects_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_projects_default_answer() -> Case[ProjectPage]:
    return Case.branch_result(LISTED, ProjectPage(projects=(Project(id=3001, name='Meridian Website', is_active=True),)))

setattr(list_projects_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_projects_invalid_key() -> Case[ProjectPage]:
    return Case.branch_result(PROVIDER_REJECTED, ProjectPage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listProjects", "Harvest rejected the token."))

setattr(list_projects_invalid_key, '__module__', "dex_connectors.harvest.harvestmock")

def get_time_entry_found(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_time_entry_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_time_entry_not_found(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_time_entry_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_time_entry_provider_rejected(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_time_entry_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_time_entry_invalid_response(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_time_entry_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_time_entry_defect(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_time_entry_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_time_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[TimeEntry]:
    return Case.retry(failure, after_seconds)

setattr(get_time_entry_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_time_entry_default_answer() -> Case[TimeEntry]:
    return Case.branch_result(FOUND, TimeEntry(id=4001, project=TimeEntryProject(id=3001), hours=2.5, spent_date='2026-10-28'))

setattr(get_time_entry_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def get_project_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def get_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def get_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def get_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.harvest.harvestmock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.harvest.harvestmock")

def get_project_default_answer() -> Case[Project]:
    return Case.branch_result(FOUND, Project(id=3001, name='Meridian Website', is_active=True))

setattr(get_project_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_time_entries_listed(value: TimeEntryPage, failure: Failure | None = None) -> Case[TimeEntryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_time_entries_listed, '__module__', "dex_connectors.harvest.harvestmock")

def list_time_entries_provider_rejected(value: TimeEntryPage, failure: Failure | None = None) -> Case[TimeEntryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_time_entries_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def list_time_entries_invalid_response(value: TimeEntryPage, failure: Failure | None = None) -> Case[TimeEntryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_time_entries_invalid_response, '__module__', "dex_connectors.harvest.harvestmock")

def list_time_entries_defect(value: TimeEntryPage, failure: Failure | None = None) -> Case[TimeEntryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_time_entries_defect, '__module__', "dex_connectors.harvest.harvestmock")

def list_time_entries_retry(failure: Failure, after_seconds: float = 0) -> Case[TimeEntryPage]:
    return Case.retry(failure, after_seconds)

setattr(list_time_entries_retry, '__module__', "dex_connectors.harvest.harvestmock")

def list_time_entries_default_answer() -> Case[TimeEntryPage]:
    return Case.branch_result(LISTED, TimeEntryPage(time_entries=(TimeEntry(id=4001, project=TimeEntryProject(id=3001), hours=2.5, spent_date='2026-10-28'),)))

setattr(list_time_entries_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def list_time_entries_invalid_key() -> Case[TimeEntryPage]:
    return Case.branch_result(PROVIDER_REJECTED, TimeEntryPage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listTimeEntries", "Harvest rejected the token."))

setattr(list_time_entries_invalid_key, '__module__', "dex_connectors.harvest.harvestmock")

def delete_client_deleted(value: DeletedClient, failure: Failure | None = None) -> Case[DeletedClient]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_client_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_client_not_found(value: DeletedClient, failure: Failure | None = None) -> Case[DeletedClient]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_client_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_client_provider_rejected(value: DeletedClient, failure: Failure | None = None) -> Case[DeletedClient]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_client_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_client_defect(value: DeletedClient, failure: Failure | None = None) -> Case[DeletedClient]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_client_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_client_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedClient]:
    return Case.retry(failure, after_seconds)

setattr(delete_client_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_client_default_answer() -> Case[DeletedClient]:
    return Case.branch_result(DELETED, DeletedClient(id=2001))

setattr(delete_client_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_project_deleted(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_project_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_project_not_found(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_project_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_project_provider_rejected(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_project_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_project_defect(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_project_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_project_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedProject]:
    return Case.retry(failure, after_seconds)

setattr(delete_project_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_project_default_answer() -> Case[DeletedProject]:
    return Case.branch_result(DELETED, DeletedProject(id=3001))

setattr(delete_project_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_deleted(value: DeletedTimeEntry, failure: Failure | None = None) -> Case[DeletedTimeEntry]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_time_entry_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_not_found(value: DeletedTimeEntry, failure: Failure | None = None) -> Case[DeletedTimeEntry]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_time_entry_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_provider_rejected(value: DeletedTimeEntry, failure: Failure | None = None) -> Case[DeletedTimeEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_time_entry_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_defect(value: DeletedTimeEntry, failure: Failure | None = None) -> Case[DeletedTimeEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_time_entry_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTimeEntry]:
    return Case.retry(failure, after_seconds)

setattr(delete_time_entry_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_default_answer() -> Case[DeletedTimeEntry]:
    return Case.branch_result(DELETED, DeletedTimeEntry(id=4001))

setattr(delete_time_entry_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_external_reference_deleted(value: DeletedTimeEntryExternalReference, failure: Failure | None = None) -> Case[DeletedTimeEntryExternalReference]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_time_entry_external_reference_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_external_reference_not_found(value: DeletedTimeEntryExternalReference, failure: Failure | None = None) -> Case[DeletedTimeEntryExternalReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_time_entry_external_reference_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_external_reference_provider_rejected(value: DeletedTimeEntryExternalReference, failure: Failure | None = None) -> Case[DeletedTimeEntryExternalReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_time_entry_external_reference_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_external_reference_defect(value: DeletedTimeEntryExternalReference, failure: Failure | None = None) -> Case[DeletedTimeEntryExternalReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_time_entry_external_reference_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_external_reference_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTimeEntryExternalReference]:
    return Case.retry(failure, after_seconds)

setattr(delete_time_entry_external_reference_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_time_entry_external_reference_default_answer() -> Case[DeletedTimeEntryExternalReference]:
    return Case.branch_result(DELETED, DeletedTimeEntryExternalReference(id=4001))

setattr(delete_time_entry_external_reference_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_user_deleted(value: DeletedUser, failure: Failure | None = None) -> Case[DeletedUser]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_user_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_user_not_found(value: DeletedUser, failure: Failure | None = None) -> Case[DeletedUser]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_user_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_user_provider_rejected(value: DeletedUser, failure: Failure | None = None) -> Case[DeletedUser]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_user_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_user_defect(value: DeletedUser, failure: Failure | None = None) -> Case[DeletedUser]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_user_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_user_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedUser]:
    return Case.retry(failure, after_seconds)

setattr(delete_user_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_user_default_answer() -> Case[DeletedUser]:
    return Case.branch_result(DELETED, DeletedUser(id=6001))

setattr(delete_user_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_contact_deleted(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_contact_not_found(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_contact_provider_rejected(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_contact_defect(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContact]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_contact_default_answer() -> Case[DeletedContact]:
    return Case.branch_result(DELETED, DeletedContact(id=7001))

setattr(delete_contact_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_task_deleted(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_task_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_task_not_found(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_task_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_task_provider_rejected(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_task_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_task_defect(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_task_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_task_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTask]:
    return Case.retry(failure, after_seconds)

setattr(delete_task_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_task_default_answer() -> Case[DeletedTask]:
    return Case.branch_result(DELETED, DeletedTask(id=8001))

setattr(delete_task_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_invoice_deleted(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_invoice_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_invoice_not_found(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_invoice_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_invoice_provider_rejected(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_invoice_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_invoice_defect(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_invoice_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedInvoice]:
    return Case.retry(failure, after_seconds)

setattr(delete_invoice_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_invoice_default_answer() -> Case[DeletedInvoice]:
    return Case.branch_result(DELETED, DeletedInvoice(id=9001))

setattr(delete_invoice_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_expense_deleted(value: DeletedExpense, failure: Failure | None = None) -> Case[DeletedExpense]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_expense_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_expense_not_found(value: DeletedExpense, failure: Failure | None = None) -> Case[DeletedExpense]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_expense_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_expense_provider_rejected(value: DeletedExpense, failure: Failure | None = None) -> Case[DeletedExpense]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_expense_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_expense_defect(value: DeletedExpense, failure: Failure | None = None) -> Case[DeletedExpense]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_expense_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_expense_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedExpense]:
    return Case.retry(failure, after_seconds)

setattr(delete_expense_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_expense_default_answer() -> Case[DeletedExpense]:
    return Case.branch_result(DELETED, DeletedExpense(id=10001))

setattr(delete_expense_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def delete_estimate_deleted(value: DeletedEstimate, failure: Failure | None = None) -> Case[DeletedEstimate]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_estimate_deleted, '__module__', "dex_connectors.harvest.harvestmock")

def delete_estimate_not_found(value: DeletedEstimate, failure: Failure | None = None) -> Case[DeletedEstimate]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_estimate_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def delete_estimate_provider_rejected(value: DeletedEstimate, failure: Failure | None = None) -> Case[DeletedEstimate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_estimate_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def delete_estimate_defect(value: DeletedEstimate, failure: Failure | None = None) -> Case[DeletedEstimate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_estimate_defect, '__module__', "dex_connectors.harvest.harvestmock")

def delete_estimate_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedEstimate]:
    return Case.retry(failure, after_seconds)

setattr(delete_estimate_retry, '__module__', "dex_connectors.harvest.harvestmock")

def delete_estimate_default_answer() -> Case[DeletedEstimate]:
    return Case.branch_result(DELETED, DeletedEstimate(id=12001))

setattr(delete_estimate_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_client_updated(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_client_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_client_not_found(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_client_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_client_provider_rejected(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_client_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_client_defect(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_client_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_client_retry(failure: Failure, after_seconds: float = 0) -> Case[ClientRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_client_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_client_default_answer() -> Case[ClientRecord]:
    return Case.branch_result(UPDATED, ClientRecord(id=2001, name='Meridian', is_active=True))

setattr(update_client_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_project_updated(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(update_project_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_project_default_answer() -> Case[Project]:
    return Case.branch_result(UPDATED, Project(id=3001, name='Meridian Website', is_active=True))

setattr(update_project_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_time_entry_updated(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_time_entry_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_time_entry_not_found(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_time_entry_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_time_entry_provider_rejected(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_time_entry_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_time_entry_defect(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_time_entry_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_time_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[TimeEntry]:
    return Case.retry(failure, after_seconds)

setattr(update_time_entry_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_time_entry_default_answer() -> Case[TimeEntry]:
    return Case.branch_result(UPDATED, TimeEntry(id=4001, project=TimeEntryProject(id=3001), hours=2.5, spent_date='2026-10-28'))

setattr(update_time_entry_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_user_updated(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_user_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_user_not_found(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_user_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_user_provider_rejected(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_user_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_user_defect(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_user_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_user_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_user_default_answer() -> Case[UserRecord]:
    return Case.branch_result(UPDATED, UserRecord(id=6001, first_name='Ada', last_name='Lee', email='ada@example.com', is_active=True))

setattr(update_user_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_contact_updated(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_contact_not_found(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_contact_provider_rejected(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_contact_defect(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_contact_default_answer() -> Case[ContactRecord]:
    return Case.branch_result(UPDATED, ContactRecord(id=7001, client_id=2001, first_name='Ada', last_name='Lee', email='ada@example.com'))

setattr(update_contact_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_company_updated(value: CompanyRecord, failure: Failure | None = None) -> Case[CompanyRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_company_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_company_provider_rejected(value: CompanyRecord, failure: Failure | None = None) -> Case[CompanyRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_company_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_company_defect(value: CompanyRecord, failure: Failure | None = None) -> Case[CompanyRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_company_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_company_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_company_default_answer() -> Case[CompanyRecord]:
    return Case.branch_result(UPDATED, CompanyRecord(name='Meridian', full_domain='meridian.harvestapp.com', is_active=True, wants_timestamp_timers=False, weekly_capacity_seconds=144000))

setattr(update_company_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_task_updated(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_task_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_task_not_found(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_task_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_task_provider_rejected(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_task_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_task_defect(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_task_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_task_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_task_default_answer() -> Case[TaskRecord]:
    return Case.branch_result(UPDATED, TaskRecord(id=8001, name='Planning', is_active=True))

setattr(update_task_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_invoice_updated(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_invoice_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_invoice_not_found(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_invoice_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_invoice_provider_rejected(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_invoice_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_invoice_defect(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_invoice_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_invoice_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_invoice_default_answer() -> Case[InvoiceRecord]:
    return Case.branch_result(UPDATED, InvoiceRecord(id=9001, client_id=2001, number='INV-1001', subject='Planning', state='draft', amount=100))

setattr(update_invoice_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_expense_updated(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_expense_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_expense_not_found(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_expense_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_expense_provider_rejected(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_expense_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_expense_defect(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_expense_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_expense_retry(failure: Failure, after_seconds: float = 0) -> Case[ExpenseRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_expense_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_expense_default_answer() -> Case[ExpenseRecord]:
    return Case.branch_result(UPDATED, ExpenseRecord(id=10001, project_id=3001, category_id=11001, notes='Team lunch', total_cost=45, spent_date='2026-11-01', billable=True))

setattr(update_expense_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def update_estimate_updated(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_estimate_updated, '__module__', "dex_connectors.harvest.harvestmock")

def update_estimate_not_found(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_estimate_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def update_estimate_provider_rejected(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_estimate_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def update_estimate_defect(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_estimate_defect, '__module__', "dex_connectors.harvest.harvestmock")

def update_estimate_retry(failure: Failure, after_seconds: float = 0) -> Case[EstimateRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_estimate_retry, '__module__', "dex_connectors.harvest.harvestmock")

def update_estimate_default_answer() -> Case[EstimateRecord]:
    return Case.branch_result(UPDATED, EstimateRecord(id=12001, client_id=2001, number='EST-1001', subject='Planning', state='draft', amount=100))

setattr(update_estimate_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def stop_time_entry_stopped(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(STOPPED, value, failure)

setattr(stop_time_entry_stopped, '__module__', "dex_connectors.harvest.harvestmock")

def stop_time_entry_not_found(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(stop_time_entry_not_found, '__module__', "dex_connectors.harvest.harvestmock")

def stop_time_entry_provider_rejected(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(stop_time_entry_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def stop_time_entry_defect(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(stop_time_entry_defect, '__module__', "dex_connectors.harvest.harvestmock")

def stop_time_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[TimeEntry]:
    return Case.retry(failure, after_seconds)

setattr(stop_time_entry_retry, '__module__', "dex_connectors.harvest.harvestmock")

def stop_time_entry_default_answer() -> Case[TimeEntry]:
    return Case.branch_result(STOPPED, TimeEntry(id=4001, project=TimeEntryProject(id=3001), hours=2.5, spent_date='2026-10-28'))

setattr(stop_time_entry_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_client_created(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_client_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_client_provider_rejected(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_client_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_client_uncertain(value: ClientRecord, failure: Failure) -> Case[ClientRecord]:
    return Case.uncertain(value, failure)

setattr(create_client_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_client_defect(value: ClientRecord, failure: Failure | None = None) -> Case[ClientRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_client_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_client_retry(failure: Failure, after_seconds: float = 0) -> Case[ClientRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_client_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_client_default_answer() -> Case[ClientRecord]:
    return Case.branch_result(CREATED, ClientRecord(id=2001, name='Meridian', is_active=True))

setattr(create_client_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_contact_created(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_contact_provider_rejected(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_contact_uncertain(value: ContactRecord, failure: Failure) -> Case[ContactRecord]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_contact_defect(value: ContactRecord, failure: Failure | None = None) -> Case[ContactRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_contact_default_answer() -> Case[ContactRecord]:
    return Case.branch_result(CREATED, ContactRecord(id=7001, client_id=2001, first_name='Ada', last_name='Lee', email='ada@example.com'))

setattr(create_contact_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_estimate_created(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_estimate_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_estimate_provider_rejected(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_estimate_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_estimate_uncertain(value: EstimateRecord, failure: Failure) -> Case[EstimateRecord]:
    return Case.uncertain(value, failure)

setattr(create_estimate_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_estimate_defect(value: EstimateRecord, failure: Failure | None = None) -> Case[EstimateRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_estimate_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_estimate_retry(failure: Failure, after_seconds: float = 0) -> Case[EstimateRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_estimate_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_estimate_default_answer() -> Case[EstimateRecord]:
    return Case.branch_result(CREATED, EstimateRecord(id=12001, client_id=2001, number='EST-1001', subject='Planning', state='draft', amount=100))

setattr(create_estimate_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_expense_created(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_expense_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_expense_provider_rejected(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_expense_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_expense_uncertain(value: ExpenseRecord, failure: Failure) -> Case[ExpenseRecord]:
    return Case.uncertain(value, failure)

setattr(create_expense_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_expense_defect(value: ExpenseRecord, failure: Failure | None = None) -> Case[ExpenseRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_expense_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_expense_retry(failure: Failure, after_seconds: float = 0) -> Case[ExpenseRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_expense_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_expense_default_answer() -> Case[ExpenseRecord]:
    return Case.branch_result(CREATED, ExpenseRecord(id=10001, project_id=3001, category_id=11001, notes='Team lunch', total_cost=45, spent_date='2026-11-01', billable=True))

setattr(create_expense_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_invoice_created(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_invoice_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_invoice_provider_rejected(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_invoice_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_invoice_uncertain(value: InvoiceRecord, failure: Failure) -> Case[InvoiceRecord]:
    return Case.uncertain(value, failure)

setattr(create_invoice_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_invoice_defect(value: InvoiceRecord, failure: Failure | None = None) -> Case[InvoiceRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_invoice_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_invoice_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_invoice_default_answer() -> Case[InvoiceRecord]:
    return Case.branch_result(CREATED, InvoiceRecord(id=9001, client_id=2001, number='INV-1001', subject='Planning', state='draft', amount=100))

setattr(create_invoice_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_project_created(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_project_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_project_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_project_uncertain(value: Project, failure: Failure) -> Case[Project]:
    return Case.uncertain(value, failure)

setattr(create_project_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_project_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(create_project_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_project_default_answer() -> Case[Project]:
    return Case.branch_result(CREATED, Project(id=3001, name='Meridian Website', is_active=True))

setattr(create_project_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_task_created(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_task_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_task_provider_rejected(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_task_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_task_uncertain(value: TaskRecord, failure: Failure) -> Case[TaskRecord]:
    return Case.uncertain(value, failure)

setattr(create_task_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_task_defect(value: TaskRecord, failure: Failure | None = None) -> Case[TaskRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_task_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_task_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_task_default_answer() -> Case[TaskRecord]:
    return Case.branch_result(CREATED, TaskRecord(id=8001, name='Planning', is_active=True))

setattr(create_task_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_duration_created(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_time_entry_by_duration_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_duration_provider_rejected(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_time_entry_by_duration_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_duration_uncertain(value: TimeEntry, failure: Failure) -> Case[TimeEntry]:
    return Case.uncertain(value, failure)

setattr(create_time_entry_by_duration_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_duration_defect(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_time_entry_by_duration_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_duration_retry(failure: Failure, after_seconds: float = 0) -> Case[TimeEntry]:
    return Case.retry(failure, after_seconds)

setattr(create_time_entry_by_duration_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_duration_default_answer() -> Case[TimeEntry]:
    return Case.branch_result(CREATED, TimeEntry(id=4001, project=TimeEntryProject(id=3001), hours=2.5, spent_date='2026-10-28'))

setattr(create_time_entry_by_duration_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_start_end_created(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_time_entry_by_start_end_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_start_end_provider_rejected(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_time_entry_by_start_end_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_start_end_uncertain(value: TimeEntry, failure: Failure) -> Case[TimeEntry]:
    return Case.uncertain(value, failure)

setattr(create_time_entry_by_start_end_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_start_end_defect(value: TimeEntry, failure: Failure | None = None) -> Case[TimeEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_time_entry_by_start_end_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_start_end_retry(failure: Failure, after_seconds: float = 0) -> Case[TimeEntry]:
    return Case.retry(failure, after_seconds)

setattr(create_time_entry_by_start_end_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_time_entry_by_start_end_default_answer() -> Case[TimeEntry]:
    return Case.branch_result(CREATED, TimeEntry(id=4001, project=TimeEntryProject(id=3001), hours=2.5, spent_date='2026-10-28'))

setattr(create_time_entry_by_start_end_default_answer, '__module__', "dex_connectors.harvest.harvestmock")

def create_user_created(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_user_created, '__module__', "dex_connectors.harvest.harvestmock")

def create_user_provider_rejected(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_user_provider_rejected, '__module__', "dex_connectors.harvest.harvestmock")

def create_user_uncertain(value: UserRecord, failure: Failure) -> Case[UserRecord]:
    return Case.uncertain(value, failure)

setattr(create_user_uncertain, '__module__', "dex_connectors.harvest.harvestmock")

def create_user_defect(value: UserRecord, failure: Failure | None = None) -> Case[UserRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_user_defect, '__module__', "dex_connectors.harvest.harvestmock")

def create_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_user_retry, '__module__', "dex_connectors.harvest.harvestmock")

def create_user_default_answer() -> Case[UserRecord]:
    return Case.branch_result(CREATED, UserRecord(id=6001, first_name='Ada', last_name='Lee', email='ada@example.com', is_active=True))

setattr(create_user_default_answer, '__module__', "dex_connectors.harvest.harvestmock")


class Mock:

    def __init__(self, connection_name: str = "harvest") -> None:
        self.get_company_script: Query[GetCompanyInput, CompanyRecord] = Query(GET_COMPANY_DEFINITION)
        self.get_company_script.default(get_company_default_answer())
        self.list_clients_script: Query[ListClientsInput, ClientPage] = Query(LIST_CLIENTS_DEFINITION)
        self.list_clients_script.default(list_clients_default_answer())
        self.get_client_script: Query[GetClientInput, ClientRecord] = Query(GET_CLIENT_DEFINITION)
        self.get_client_script.default(get_client_default_answer())
        self.list_contacts_script: Query[ListContactsInput, ContactPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_default_answer())
        self.get_contact_script: Query[GetContactInput, ContactRecord] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_default_answer())
        self.list_tasks_script: Query[ListTasksInput, TaskPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_default_answer())
        self.get_task_script: Query[GetTaskInput, TaskRecord] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_default_answer())
        self.list_invoices_script: Query[ListInvoicesInput, InvoicePage] = Query(LIST_INVOICES_DEFINITION)
        self.list_invoices_script.default(list_invoices_default_answer())
        self.get_invoice_script: Query[GetInvoiceInput, InvoiceRecord] = Query(GET_INVOICE_DEFINITION)
        self.get_invoice_script.default(get_invoice_default_answer())
        self.list_expenses_script: Query[ListExpensesInput, ExpensePage] = Query(LIST_EXPENSES_DEFINITION)
        self.list_expenses_script.default(list_expenses_default_answer())
        self.get_expense_script: Query[GetExpenseInput, ExpenseRecord] = Query(GET_EXPENSE_DEFINITION)
        self.get_expense_script.default(get_expense_default_answer())
        self.list_estimates_script: Query[ListEstimatesInput, EstimatePage] = Query(LIST_ESTIMATES_DEFINITION)
        self.list_estimates_script.default(list_estimates_default_answer())
        self.get_estimate_script: Query[GetEstimateInput, EstimateRecord] = Query(GET_ESTIMATE_DEFINITION)
        self.get_estimate_script.default(get_estimate_default_answer())
        self.list_users_script: Query[ListUsersInput, UserPage] = Query(LIST_USERS_DEFINITION)
        self.list_users_script.default(list_users_default_answer())
        self.get_user_script: Query[GetUserInput, UserRecord] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_default_answer())
        self.get_current_user_script: Query[GetCurrentUserInput, UserRecord] = Query(GET_CURRENT_USER_DEFINITION)
        self.get_current_user_script.default(get_current_user_default_answer())
        self.list_projects_script: Query[ListProjectsInput, ProjectPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_default_answer())
        self.get_time_entry_script: Query[GetTimeEntryInput, TimeEntry] = Query(GET_TIME_ENTRY_DEFINITION)
        self.get_time_entry_script.default(get_time_entry_default_answer())
        self.get_project_script: Query[GetProjectInput, Project] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_default_answer())
        self.list_time_entries_script: Query[ListTimeEntriesInput, TimeEntryPage] = Query(LIST_TIME_ENTRIES_DEFINITION)
        self.list_time_entries_script.default(list_time_entries_default_answer())
        self.delete_client_script: Mutation[DeleteClientInput, DeletedClient] = Mutation(DELETE_CLIENT_DEFINITION)
        self.delete_client_script.default(delete_client_default_answer())
        self.delete_project_script: Mutation[DeleteProjectInput, DeletedProject] = Mutation(DELETE_PROJECT_DEFINITION)
        self.delete_project_script.default(delete_project_default_answer())
        self.delete_time_entry_script: Mutation[DeleteTimeEntryInput, DeletedTimeEntry] = Mutation(DELETE_TIME_ENTRY_DEFINITION)
        self.delete_time_entry_script.default(delete_time_entry_default_answer())
        self.delete_time_entry_external_reference_script: Mutation[DeleteTimeEntryInput, DeletedTimeEntryExternalReference] = Mutation(DELETE_TIME_ENTRY_EXTERNAL_REFERENCE_DEFINITION)
        self.delete_time_entry_external_reference_script.default(delete_time_entry_external_reference_default_answer())
        self.delete_user_script: Mutation[DeleteUserInput, DeletedUser] = Mutation(DELETE_USER_DEFINITION)
        self.delete_user_script.default(delete_user_default_answer())
        self.delete_contact_script: Mutation[DeleteContactInput, DeletedContact] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_default_answer())
        self.delete_task_script: Mutation[DeleteTaskInput, DeletedTask] = Mutation(DELETE_TASK_DEFINITION)
        self.delete_task_script.default(delete_task_default_answer())
        self.delete_invoice_script: Mutation[DeleteInvoiceInput, DeletedInvoice] = Mutation(DELETE_INVOICE_DEFINITION)
        self.delete_invoice_script.default(delete_invoice_default_answer())
        self.delete_expense_script: Mutation[DeleteExpenseInput, DeletedExpense] = Mutation(DELETE_EXPENSE_DEFINITION)
        self.delete_expense_script.default(delete_expense_default_answer())
        self.delete_estimate_script: Mutation[DeleteEstimateInput, DeletedEstimate] = Mutation(DELETE_ESTIMATE_DEFINITION)
        self.delete_estimate_script.default(delete_estimate_default_answer())
        self.update_client_script: Mutation[UpdateClientInput, ClientRecord] = Mutation(UPDATE_CLIENT_DEFINITION)
        self.update_client_script.default(update_client_default_answer())
        self.update_project_script: Mutation[UpdateProjectInput, Project] = Mutation(UPDATE_PROJECT_DEFINITION)
        self.update_project_script.default(update_project_default_answer())
        self.update_time_entry_script: Mutation[UpdateTimeEntryInput, TimeEntry] = Mutation(UPDATE_TIME_ENTRY_DEFINITION)
        self.update_time_entry_script.default(update_time_entry_default_answer())
        self.update_user_script: Mutation[UpdateUserInput, UserRecord] = Mutation(UPDATE_USER_DEFINITION)
        self.update_user_script.default(update_user_default_answer())
        self.update_contact_script: Mutation[UpdateContactInput, ContactRecord] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_default_answer())
        self.update_company_script: Mutation[UpdateCompanyInput, CompanyRecord] = Mutation(UPDATE_COMPANY_DEFINITION)
        self.update_company_script.default(update_company_default_answer())
        self.update_task_script: Mutation[UpdateTaskInput, TaskRecord] = Mutation(UPDATE_TASK_DEFINITION)
        self.update_task_script.default(update_task_default_answer())
        self.update_invoice_script: Mutation[UpdateInvoiceInput, InvoiceRecord] = Mutation(UPDATE_INVOICE_DEFINITION)
        self.update_invoice_script.default(update_invoice_default_answer())
        self.update_expense_script: Mutation[UpdateExpenseInput, ExpenseRecord] = Mutation(UPDATE_EXPENSE_DEFINITION)
        self.update_expense_script.default(update_expense_default_answer())
        self.update_estimate_script: Mutation[UpdateEstimateInput, EstimateRecord] = Mutation(UPDATE_ESTIMATE_DEFINITION)
        self.update_estimate_script.default(update_estimate_default_answer())
        self.stop_time_entry_script: Mutation[TimeEntryActionInput, TimeEntry] = Mutation(STOP_TIME_ENTRY_DEFINITION)
        self.stop_time_entry_script.default(stop_time_entry_default_answer())
        self.create_client_script: Mutation[CreateClientInput, ClientRecord] = Mutation(CREATE_CLIENT_DEFINITION)
        self.create_client_script.default(create_client_default_answer())
        self.create_contact_script: Mutation[CreateContactInput, ContactRecord] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_default_answer())
        self.create_estimate_script: Mutation[CreateEstimateInput, EstimateRecord] = Mutation(CREATE_ESTIMATE_DEFINITION)
        self.create_estimate_script.default(create_estimate_default_answer())
        self.create_expense_script: Mutation[CreateExpenseInput, ExpenseRecord] = Mutation(CREATE_EXPENSE_DEFINITION)
        self.create_expense_script.default(create_expense_default_answer())
        self.create_invoice_script: Mutation[CreateInvoiceInput, InvoiceRecord] = Mutation(CREATE_INVOICE_DEFINITION)
        self.create_invoice_script.default(create_invoice_default_answer())
        self.create_project_script: Mutation[CreateProjectInput, Project] = Mutation(CREATE_PROJECT_DEFINITION)
        self.create_project_script.default(create_project_default_answer())
        self.create_task_script: Mutation[CreateTaskInput, TaskRecord] = Mutation(CREATE_TASK_DEFINITION)
        self.create_task_script.default(create_task_default_answer())
        self.create_time_entry_by_duration_script: Mutation[CreateTimeEntryByDurationInput, TimeEntry] = Mutation(CREATE_TIME_ENTRY_BY_DURATION_DEFINITION)
        self.create_time_entry_by_duration_script.default(create_time_entry_by_duration_default_answer())
        self.create_time_entry_by_start_end_script: Mutation[CreateTimeEntryByStartEndInput, TimeEntry] = Mutation(CREATE_TIME_ENTRY_BY_START_END_DEFINITION)
        self.create_time_entry_by_start_end_script.default(create_time_entry_by_start_end_default_answer())
        self.create_user_script: Mutation[CreateUserInput, UserRecord] = Mutation(CREATE_USER_DEFINITION)
        self.create_user_script.default(create_user_default_answer())
        self._connection = new_connection_with_operations(
            get_company=self.get_company_script,
            list_clients=self.list_clients_script,
            get_client=self.get_client_script,
            list_contacts=self.list_contacts_script,
            get_contact=self.get_contact_script,
            list_tasks=self.list_tasks_script,
            get_task=self.get_task_script,
            list_invoices=self.list_invoices_script,
            get_invoice=self.get_invoice_script,
            list_expenses=self.list_expenses_script,
            get_expense=self.get_expense_script,
            list_estimates=self.list_estimates_script,
            get_estimate=self.get_estimate_script,
            list_users=self.list_users_script,
            get_user=self.get_user_script,
            get_current_user=self.get_current_user_script,
            list_projects=self.list_projects_script,
            get_time_entry=self.get_time_entry_script,
            get_project=self.get_project_script,
            list_time_entries=self.list_time_entries_script,
            delete_client=self.delete_client_script,
            delete_project=self.delete_project_script,
            delete_time_entry=self.delete_time_entry_script,
            delete_time_entry_external_reference=self.delete_time_entry_external_reference_script,
            delete_user=self.delete_user_script,
            delete_contact=self.delete_contact_script,
            delete_task=self.delete_task_script,
            delete_invoice=self.delete_invoice_script,
            delete_expense=self.delete_expense_script,
            delete_estimate=self.delete_estimate_script,
            update_client=self.update_client_script,
            update_project=self.update_project_script,
            update_time_entry=self.update_time_entry_script,
            update_user=self.update_user_script,
            update_contact=self.update_contact_script,
            update_company=self.update_company_script,
            update_task=self.update_task_script,
            update_invoice=self.update_invoice_script,
            update_expense=self.update_expense_script,
            update_estimate=self.update_estimate_script,
            stop_time_entry=self.stop_time_entry_script,
            create_client=self.create_client_script,
            create_contact=self.create_contact_script,
            create_estimate=self.create_estimate_script,
            create_expense=self.create_expense_script,
            create_invoice=self.create_invoice_script,
            create_project=self.create_project_script,
            create_task=self.create_task_script,
            create_time_entry_by_duration=self.create_time_entry_by_duration_script,
            create_time_entry_by_start_end=self.create_time_entry_by_start_end_script,
            create_user=self.create_user_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.harvest.harvestmock")

__all__ = [
    "Mock",
    "get_company_found",
    "get_company_provider_rejected",
    "get_company_invalid_response",
    "get_company_defect",
    "get_company_retry",
    "get_company_default_answer",
    "list_clients_listed",
    "list_clients_provider_rejected",
    "list_clients_invalid_response",
    "list_clients_defect",
    "list_clients_retry",
    "list_clients_default_answer",
    "get_client_found",
    "get_client_not_found",
    "get_client_provider_rejected",
    "get_client_invalid_response",
    "get_client_defect",
    "get_client_retry",
    "get_client_default_answer",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_default_answer",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_default_answer",
    "list_tasks_listed",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_default_answer",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_default_answer",
    "list_invoices_listed",
    "list_invoices_provider_rejected",
    "list_invoices_invalid_response",
    "list_invoices_defect",
    "list_invoices_retry",
    "list_invoices_default_answer",
    "get_invoice_found",
    "get_invoice_not_found",
    "get_invoice_provider_rejected",
    "get_invoice_invalid_response",
    "get_invoice_defect",
    "get_invoice_retry",
    "get_invoice_default_answer",
    "list_expenses_listed",
    "list_expenses_provider_rejected",
    "list_expenses_invalid_response",
    "list_expenses_defect",
    "list_expenses_retry",
    "list_expenses_default_answer",
    "get_expense_found",
    "get_expense_not_found",
    "get_expense_provider_rejected",
    "get_expense_invalid_response",
    "get_expense_defect",
    "get_expense_retry",
    "get_expense_default_answer",
    "list_estimates_listed",
    "list_estimates_provider_rejected",
    "list_estimates_invalid_response",
    "list_estimates_defect",
    "list_estimates_retry",
    "list_estimates_default_answer",
    "get_estimate_found",
    "get_estimate_not_found",
    "get_estimate_provider_rejected",
    "get_estimate_invalid_response",
    "get_estimate_defect",
    "get_estimate_retry",
    "get_estimate_default_answer",
    "list_users_listed",
    "list_users_provider_rejected",
    "list_users_invalid_response",
    "list_users_defect",
    "list_users_retry",
    "list_users_default_answer",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_default_answer",
    "get_current_user_found",
    "get_current_user_provider_rejected",
    "get_current_user_invalid_response",
    "get_current_user_defect",
    "get_current_user_retry",
    "get_current_user_default_answer",
    "list_projects_listed",
    "list_projects_provider_rejected",
    "list_projects_invalid_response",
    "list_projects_defect",
    "list_projects_retry",
    "list_projects_default_answer",
    "list_projects_invalid_key",
    "get_time_entry_found",
    "get_time_entry_not_found",
    "get_time_entry_provider_rejected",
    "get_time_entry_invalid_response",
    "get_time_entry_defect",
    "get_time_entry_retry",
    "get_time_entry_default_answer",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_default_answer",
    "list_time_entries_listed",
    "list_time_entries_provider_rejected",
    "list_time_entries_invalid_response",
    "list_time_entries_defect",
    "list_time_entries_retry",
    "list_time_entries_default_answer",
    "list_time_entries_invalid_key",
    "delete_client_deleted",
    "delete_client_not_found",
    "delete_client_provider_rejected",
    "delete_client_defect",
    "delete_client_retry",
    "delete_client_default_answer",
    "delete_project_deleted",
    "delete_project_not_found",
    "delete_project_provider_rejected",
    "delete_project_defect",
    "delete_project_retry",
    "delete_project_default_answer",
    "delete_time_entry_deleted",
    "delete_time_entry_not_found",
    "delete_time_entry_provider_rejected",
    "delete_time_entry_defect",
    "delete_time_entry_retry",
    "delete_time_entry_default_answer",
    "delete_time_entry_external_reference_deleted",
    "delete_time_entry_external_reference_not_found",
    "delete_time_entry_external_reference_provider_rejected",
    "delete_time_entry_external_reference_defect",
    "delete_time_entry_external_reference_retry",
    "delete_time_entry_external_reference_default_answer",
    "delete_user_deleted",
    "delete_user_not_found",
    "delete_user_provider_rejected",
    "delete_user_defect",
    "delete_user_retry",
    "delete_user_default_answer",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_default_answer",
    "delete_task_deleted",
    "delete_task_not_found",
    "delete_task_provider_rejected",
    "delete_task_defect",
    "delete_task_retry",
    "delete_task_default_answer",
    "delete_invoice_deleted",
    "delete_invoice_not_found",
    "delete_invoice_provider_rejected",
    "delete_invoice_defect",
    "delete_invoice_retry",
    "delete_invoice_default_answer",
    "delete_expense_deleted",
    "delete_expense_not_found",
    "delete_expense_provider_rejected",
    "delete_expense_defect",
    "delete_expense_retry",
    "delete_expense_default_answer",
    "delete_estimate_deleted",
    "delete_estimate_not_found",
    "delete_estimate_provider_rejected",
    "delete_estimate_defect",
    "delete_estimate_retry",
    "delete_estimate_default_answer",
    "update_client_updated",
    "update_client_not_found",
    "update_client_provider_rejected",
    "update_client_defect",
    "update_client_retry",
    "update_client_default_answer",
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_defect",
    "update_project_retry",
    "update_project_default_answer",
    "update_time_entry_updated",
    "update_time_entry_not_found",
    "update_time_entry_provider_rejected",
    "update_time_entry_defect",
    "update_time_entry_retry",
    "update_time_entry_default_answer",
    "update_user_updated",
    "update_user_not_found",
    "update_user_provider_rejected",
    "update_user_defect",
    "update_user_retry",
    "update_user_default_answer",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_default_answer",
    "update_company_updated",
    "update_company_provider_rejected",
    "update_company_defect",
    "update_company_retry",
    "update_company_default_answer",
    "update_task_updated",
    "update_task_not_found",
    "update_task_provider_rejected",
    "update_task_defect",
    "update_task_retry",
    "update_task_default_answer",
    "update_invoice_updated",
    "update_invoice_not_found",
    "update_invoice_provider_rejected",
    "update_invoice_defect",
    "update_invoice_retry",
    "update_invoice_default_answer",
    "update_expense_updated",
    "update_expense_not_found",
    "update_expense_provider_rejected",
    "update_expense_defect",
    "update_expense_retry",
    "update_expense_default_answer",
    "update_estimate_updated",
    "update_estimate_not_found",
    "update_estimate_provider_rejected",
    "update_estimate_defect",
    "update_estimate_retry",
    "update_estimate_default_answer",
    "stop_time_entry_stopped",
    "stop_time_entry_not_found",
    "stop_time_entry_provider_rejected",
    "stop_time_entry_defect",
    "stop_time_entry_retry",
    "stop_time_entry_default_answer",
    "create_client_created",
    "create_client_provider_rejected",
    "create_client_uncertain",
    "create_client_defect",
    "create_client_retry",
    "create_client_default_answer",
    "create_contact_created",
    "create_contact_provider_rejected",
    "create_contact_uncertain",
    "create_contact_defect",
    "create_contact_retry",
    "create_contact_default_answer",
    "create_estimate_created",
    "create_estimate_provider_rejected",
    "create_estimate_uncertain",
    "create_estimate_defect",
    "create_estimate_retry",
    "create_estimate_default_answer",
    "create_expense_created",
    "create_expense_provider_rejected",
    "create_expense_uncertain",
    "create_expense_defect",
    "create_expense_retry",
    "create_expense_default_answer",
    "create_invoice_created",
    "create_invoice_provider_rejected",
    "create_invoice_uncertain",
    "create_invoice_defect",
    "create_invoice_retry",
    "create_invoice_default_answer",
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_uncertain",
    "create_project_defect",
    "create_project_retry",
    "create_project_default_answer",
    "create_task_created",
    "create_task_provider_rejected",
    "create_task_uncertain",
    "create_task_defect",
    "create_task_retry",
    "create_task_default_answer",
    "create_time_entry_by_duration_created",
    "create_time_entry_by_duration_provider_rejected",
    "create_time_entry_by_duration_uncertain",
    "create_time_entry_by_duration_defect",
    "create_time_entry_by_duration_retry",
    "create_time_entry_by_duration_default_answer",
    "create_time_entry_by_start_end_created",
    "create_time_entry_by_start_end_provider_rejected",
    "create_time_entry_by_start_end_uncertain",
    "create_time_entry_by_start_end_defect",
    "create_time_entry_by_start_end_retry",
    "create_time_entry_by_start_end_default_answer",
    "create_user_created",
    "create_user_provider_rejected",
    "create_user_uncertain",
    "create_user_defect",
    "create_user_retry",
    "create_user_default_answer",
]
