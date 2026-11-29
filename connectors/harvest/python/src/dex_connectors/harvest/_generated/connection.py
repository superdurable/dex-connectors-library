# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CLIENT_DEFINITION, GET_COMPANY_DEFINITION, GET_CONTACT_DEFINITION, GET_CURRENT_USER_DEFINITION, GET_ESTIMATE_DEFINITION, GET_EXPENSE_DEFINITION, GET_INVOICE_DEFINITION, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, GET_TIME_ENTRY_DEFINITION, GET_USER_DEFINITION, LIST_CLIENTS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_ESTIMATES_DEFINITION, LIST_EXPENSES_DEFINITION, LIST_INVOICES_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, LIST_TIME_ENTRIES_DEFINITION, LIST_USERS_DEFINITION
from ..models import ClientPage, ClientRecord, CompanyRecord, ContactPage, ContactRecord, EstimatePage, EstimateRecord, ExpensePage, ExpenseRecord, GetClientInput, GetCompanyInput, GetContactInput, GetCurrentUserInput, GetEstimateInput, GetExpenseInput, GetInvoiceInput, GetProjectInput, GetTaskInput, GetTimeEntryInput, GetUserInput, InvoicePage, InvoiceRecord, ListClientsInput, ListContactsInput, ListEstimatesInput, ListExpensesInput, ListInvoicesInput, ListProjectsInput, ListTasksInput, ListTimeEntriesInput, ListUsersInput, Project, ProjectPage, TaskPage, TaskRecord, TimeEntry, TimeEntryPage, UserPage, UserRecord

class Connection:

    __slots__ = ('_get_company', '_list_clients', '_get_client', '_list_contacts', '_get_contact', '_list_tasks', '_get_task', '_list_invoices', '_get_invoice', '_list_expenses', '_get_expense', '_list_estimates', '_get_estimate', '_list_users', '_get_user', '_get_current_user', '_list_projects', '_get_time_entry', '_get_project', '_list_time_entries', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_company: Query[GetCompanyInput, CompanyRecord],
        list_clients: Query[ListClientsInput, ClientPage],
        get_client: Query[GetClientInput, ClientRecord],
        list_contacts: Query[ListContactsInput, ContactPage],
        get_contact: Query[GetContactInput, ContactRecord],
        list_tasks: Query[ListTasksInput, TaskPage],
        get_task: Query[GetTaskInput, TaskRecord],
        list_invoices: Query[ListInvoicesInput, InvoicePage],
        get_invoice: Query[GetInvoiceInput, InvoiceRecord],
        list_expenses: Query[ListExpensesInput, ExpensePage],
        get_expense: Query[GetExpenseInput, ExpenseRecord],
        list_estimates: Query[ListEstimatesInput, EstimatePage],
        get_estimate: Query[GetEstimateInput, EstimateRecord],
        list_users: Query[ListUsersInput, UserPage],
        get_user: Query[GetUserInput, UserRecord],
        get_current_user: Query[GetCurrentUserInput, UserRecord],
        list_projects: Query[ListProjectsInput, ProjectPage],
        get_time_entry: Query[GetTimeEntryInput, TimeEntry],
        get_project: Query[GetProjectInput, Project],
        list_time_entries: Query[ListTimeEntriesInput, TimeEntryPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_company is None or list_clients is None or get_client is None or list_contacts is None or get_contact is None or list_tasks is None or get_task is None or list_invoices is None or get_invoice is None or list_expenses is None or get_expense is None or list_estimates is None or get_estimate is None or list_users is None or get_user is None or get_current_user is None or list_projects is None or get_time_entry is None or get_project is None or list_time_entries is None:
            raise ValueError("Harvest connection provider and operations are required")
        if get_company.definition().operation != GET_COMPANY_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_clients.definition().operation != LIST_CLIENTS_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_client.definition().operation != GET_CLIENT_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_invoices.definition().operation != LIST_INVOICES_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_invoice.definition().operation != GET_INVOICE_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_expenses.definition().operation != LIST_EXPENSES_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_expense.definition().operation != GET_EXPENSE_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_estimates.definition().operation != LIST_ESTIMATES_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_estimate.definition().operation != GET_ESTIMATE_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_users.definition().operation != LIST_USERS_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_current_user.definition().operation != GET_CURRENT_USER_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_time_entry.definition().operation != GET_TIME_ENTRY_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        if list_time_entries.definition().operation != LIST_TIME_ENTRIES_DEFINITION.operation:
            raise ValueError("Harvest connection operation identity differs")
        self.reference = reference
        self._get_company = get_company
        self._list_clients = list_clients
        self._get_client = get_client
        self._list_contacts = list_contacts
        self._get_contact = get_contact
        self._list_tasks = list_tasks
        self._get_task = get_task
        self._list_invoices = list_invoices
        self._get_invoice = get_invoice
        self._list_expenses = list_expenses
        self._get_expense = get_expense
        self._list_estimates = list_estimates
        self._get_estimate = get_estimate
        self._list_users = list_users
        self._get_user = get_user
        self._get_current_user = get_current_user
        self._list_projects = list_projects
        self._get_time_entry = get_time_entry
        self._get_project = get_project
        self._list_time_entries = list_time_entries
        self._client = client

    def get_company(self) -> Query[GetCompanyInput, CompanyRecord]:
        return self._get_company

    def list_clients(self) -> Query[ListClientsInput, ClientPage]:
        return self._list_clients

    def get_client(self) -> Query[GetClientInput, ClientRecord]:
        return self._get_client

    def list_contacts(self) -> Query[ListContactsInput, ContactPage]:
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, ContactRecord]:
        return self._get_contact

    def list_tasks(self) -> Query[ListTasksInput, TaskPage]:
        return self._list_tasks

    def get_task(self) -> Query[GetTaskInput, TaskRecord]:
        return self._get_task

    def list_invoices(self) -> Query[ListInvoicesInput, InvoicePage]:
        return self._list_invoices

    def get_invoice(self) -> Query[GetInvoiceInput, InvoiceRecord]:
        return self._get_invoice

    def list_expenses(self) -> Query[ListExpensesInput, ExpensePage]:
        return self._list_expenses

    def get_expense(self) -> Query[GetExpenseInput, ExpenseRecord]:
        return self._get_expense

    def list_estimates(self) -> Query[ListEstimatesInput, EstimatePage]:
        return self._list_estimates

    def get_estimate(self) -> Query[GetEstimateInput, EstimateRecord]:
        return self._get_estimate

    def list_users(self) -> Query[ListUsersInput, UserPage]:
        return self._list_users

    def get_user(self) -> Query[GetUserInput, UserRecord]:
        return self._get_user

    def get_current_user(self) -> Query[GetCurrentUserInput, UserRecord]:
        return self._get_current_user

    def list_projects(self) -> Query[ListProjectsInput, ProjectPage]:
        return self._list_projects

    def get_time_entry(self) -> Query[GetTimeEntryInput, TimeEntry]:
        return self._get_time_entry

    def get_project(self) -> Query[GetProjectInput, Project]:
        return self._get_project

    def list_time_entries(self) -> Query[ListTimeEntriesInput, TimeEntryPage]:
        return self._list_time_entries

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "harvest.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Harvest connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.harvest.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Harvest client is required")
    return Connection(reference, client.get_company(), client.list_clients(), client.get_client(), client.list_contacts(), client.get_contact(), client.list_tasks(), client.get_task(), client.list_invoices(), client.get_invoice(), client.list_expenses(), client.get_expense(), client.list_estimates(), client.get_estimate(), client.list_users(), client.get_user(), client.get_current_user(), client.list_projects(), client.get_time_entry(), client.get_project(), client.list_time_entries(), client)

setattr(new_connection, '__module__', 'dex_connectors.harvest.connection')


def new_connection_with_operations(
    get_company: Query[GetCompanyInput, CompanyRecord],
    list_clients: Query[ListClientsInput, ClientPage],
    get_client: Query[GetClientInput, ClientRecord],
    list_contacts: Query[ListContactsInput, ContactPage],
    get_contact: Query[GetContactInput, ContactRecord],
    list_tasks: Query[ListTasksInput, TaskPage],
    get_task: Query[GetTaskInput, TaskRecord],
    list_invoices: Query[ListInvoicesInput, InvoicePage],
    get_invoice: Query[GetInvoiceInput, InvoiceRecord],
    list_expenses: Query[ListExpensesInput, ExpensePage],
    get_expense: Query[GetExpenseInput, ExpenseRecord],
    list_estimates: Query[ListEstimatesInput, EstimatePage],
    get_estimate: Query[GetEstimateInput, EstimateRecord],
    list_users: Query[ListUsersInput, UserPage],
    get_user: Query[GetUserInput, UserRecord],
    get_current_user: Query[GetCurrentUserInput, UserRecord],
    list_projects: Query[ListProjectsInput, ProjectPage],
    get_time_entry: Query[GetTimeEntryInput, TimeEntry],
    get_project: Query[GetProjectInput, Project],
    list_time_entries: Query[ListTimeEntriesInput, TimeEntryPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_company, list_clients, get_client, list_contacts, get_contact, list_tasks, get_task, list_invoices, get_invoice, list_expenses, get_expense, list_estimates, get_estimate, list_users, get_user, get_current_user, list_projects, get_time_entry, get_project, list_time_entries)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.harvest.connection')


class CredentialMaterialError(ValueError):
    "Stored Harvest credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Harvest stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Harvest stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Harvest credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Harvest credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Harvest connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Harvest project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Harvest project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.harvest.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes", "accountId"}:
        raise ValueError("Harvest configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Harvest configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Harvest configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Harvest configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "accountId" in value:
        account_id = value["accountId"]
        if not (isinstance(account_id, str)):
            raise ValueError("Harvest configuration accountId has an invalid type")
        config_arguments['account_id'] = account_id
    else:
        raise ValueError("Harvest configuration accountId is required")
    return Config(**config_arguments)
