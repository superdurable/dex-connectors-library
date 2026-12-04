# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Harvest connection and project credential binding."""

from collections.abc import Callable
from typing import Any as Any
from typing import Generic, TypedDict, TypeVar, Unpack

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import (
    CallID,
    IdempotencyKey,
    Mutation,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
)
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from . import models
from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import _decode_config, _ProjectCredentialSource
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import LIST_PROJECTS_DEFINITION as LIST_PROJECTS_DEFINITION
from .client import LIST_TIME_ENTRIES_DEFINITION as LIST_TIME_ENTRIES_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import ListProjectsInput as ListProjectsInput
from .models import ListTimeEntriesInput as ListTimeEntriesInput
from .models import ProjectPage as ProjectPage
from .models import TimeEntryPage as TimeEntryPage

Input = TypeVar("Input")
Output = TypeVar("Output")


class _AdditionalOperations(TypedDict, total=False):
    create_client: Mutation[models.CreateClientInput, models.ClientRecord]
    create_contact: Mutation[models.CreateContactInput, models.ContactRecord]
    create_estimate: Mutation[models.CreateEstimateInput, models.EstimateRecord]
    create_expense: Mutation[models.CreateExpenseInput, models.ExpenseRecord]
    create_invoice: Mutation[models.CreateInvoiceInput, models.InvoiceRecord]
    create_project: Mutation[models.CreateProjectInput, models.Project]
    create_task: Mutation[models.CreateTaskInput, models.TaskRecord]
    create_time_entry_by_duration: Mutation[models.CreateTimeEntryByDurationInput, models.TimeEntry]
    create_time_entry_by_start_end: Mutation[models.CreateTimeEntryByStartEndInput, models.TimeEntry]
    create_user: Mutation[models.CreateUserInput, models.UserRecord]
    update_client: Mutation[models.UpdateClientInput, models.ClientRecord]
    update_project: Mutation[models.UpdateProjectInput, models.Project]
    stop_time_entry: Mutation[models.TimeEntryActionInput, models.TimeEntry]
    update_time_entry: Mutation[models.UpdateTimeEntryInput, models.TimeEntry]
    update_user: Mutation[models.UpdateUserInput, models.UserRecord]
    update_contact: Mutation[models.UpdateContactInput, models.ContactRecord]
    update_company: Mutation[models.UpdateCompanyInput, models.CompanyRecord]
    update_task: Mutation[models.UpdateTaskInput, models.TaskRecord]
    update_invoice: Mutation[models.UpdateInvoiceInput, models.InvoiceRecord]
    update_expense: Mutation[models.UpdateExpenseInput, models.ExpenseRecord]
    update_estimate: Mutation[models.UpdateEstimateInput, models.EstimateRecord]
    delete_client: Mutation[models.DeleteClientInput, models.DeletedClient]
    delete_project: Mutation[models.DeleteProjectInput, models.DeletedProject]
    delete_time_entry: Mutation[models.DeleteTimeEntryInput, models.DeletedTimeEntry]
    delete_time_entry_external_reference: Mutation[
        models.DeleteTimeEntryInput, models.DeletedTimeEntryExternalReference
    ]
    delete_user: Mutation[models.DeleteUserInput, models.DeletedUser]
    delete_contact: Mutation[models.DeleteContactInput, models.DeletedContact]
    delete_task: Mutation[models.DeleteTaskInput, models.DeletedTask]
    delete_invoice: Mutation[models.DeleteInvoiceInput, models.DeletedInvoice]
    delete_expense: Mutation[models.DeleteExpenseInput, models.DeletedExpense]
    delete_estimate: Mutation[models.DeleteEstimateInput, models.DeletedEstimate]

    list_clients: Query[models.ListClientsInput, models.ClientPage]
    get_client: Query[models.GetClientInput, models.ClientRecord]
    get_project: Query[models.GetProjectInput, models.Project]
    get_time_entry: Query[models.GetTimeEntryInput, models.TimeEntry]
    list_users: Query[models.ListUsersInput, models.UserPage]
    get_user: Query[models.GetUserInput, models.UserRecord]
    get_current_user: Query[models.GetCurrentUserInput, models.UserRecord]
    list_contacts: Query[models.ListContactsInput, models.ContactPage]
    get_contact: Query[models.GetContactInput, models.ContactRecord]
    get_company: Query[models.GetCompanyInput, models.CompanyRecord]
    list_tasks: Query[models.ListTasksInput, models.TaskPage]
    get_task: Query[models.GetTaskInput, models.TaskRecord]
    list_invoices: Query[models.ListInvoicesInput, models.InvoicePage]
    get_invoice: Query[models.GetInvoiceInput, models.InvoiceRecord]
    list_expenses: Query[models.ListExpensesInput, models.ExpensePage]
    get_expense: Query[models.GetExpenseInput, models.ExpenseRecord]
    list_estimates: Query[models.ListEstimatesInput, models.EstimatePage]
    get_estimate: Query[models.GetEstimateInput, models.EstimateRecord]


class _UnboundQuery(Generic[Input, Output]):
    def __init__(self, definition: QueryDefinition) -> None:
        self._definition = definition

    def definition(self) -> QueryDefinition:
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        raise ValueError(f"Harvest query {self._definition.operation.operation_id} was not bound")


def _query(
    override: Query[Input, Output] | None,
    client: Client | None,
    factory: Callable[[Client], Query[Input, Output]],
    definition: QueryDefinition,
) -> Query[Input, Output]:
    if override is not None:
        return override
    if client is not None:
        return factory(client)
    return _UnboundQuery(definition)


class _UnboundMutation(Generic[Input, Output]):
    def __init__(self, definition: MutationDefinition) -> None:
        self._definition = definition

    def definition(self) -> MutationDefinition:
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        raise ValueError(f"Harvest mutation {self._definition.operation.operation_id} was not bound")


def _mutation(
    override: Mutation[Input, Output] | None,
    client: Client | None,
    factory: Callable[[Client], Mutation[Input, Output]],
    definition: MutationDefinition,
) -> Mutation[Input, Output]:
    if override is not None:
        return override
    if client is not None:
        return factory(client)
    return _UnboundMutation(definition)


class Connection(_GeneratedConnection):
    """Bind Harvest operations to a named connection. A client supplies any omitted operations."""

    def __init__(
        self,
        reference: ConnectionRef,
        list_projects: Query[ListProjectsInput, ProjectPage],
        list_time_entries: Query[ListTimeEntriesInput, TimeEntryPage],
        client: Client | None = None,
        **queries: Unpack[_AdditionalOperations],
    ) -> None:
        super().__init__(
            reference=reference,
            list_projects=list_projects,
            list_time_entries=list_time_entries,
            client=client,
            create_client=_mutation(
                queries.get("create_client"),
                client,
                Client.create_client,
                definitions.CREATE_CLIENT_DEFINITION,
            ),
            create_contact=_mutation(
                queries.get("create_contact"),
                client,
                Client.create_contact,
                definitions.CREATE_CONTACT_DEFINITION,
            ),
            create_estimate=_mutation(
                queries.get("create_estimate"),
                client,
                Client.create_estimate,
                definitions.CREATE_ESTIMATE_DEFINITION,
            ),
            create_expense=_mutation(
                queries.get("create_expense"),
                client,
                Client.create_expense,
                definitions.CREATE_EXPENSE_DEFINITION,
            ),
            create_invoice=_mutation(
                queries.get("create_invoice"),
                client,
                Client.create_invoice,
                definitions.CREATE_INVOICE_DEFINITION,
            ),
            create_project=_mutation(
                queries.get("create_project"),
                client,
                Client.create_project,
                definitions.CREATE_PROJECT_DEFINITION,
            ),
            create_task=_mutation(
                queries.get("create_task"), client, Client.create_task, definitions.CREATE_TASK_DEFINITION
            ),
            create_time_entry_by_duration=_mutation(
                queries.get("create_time_entry_by_duration"),
                client,
                Client.create_time_entry_by_duration,
                definitions.CREATE_TIME_ENTRY_BY_DURATION_DEFINITION,
            ),
            create_time_entry_by_start_end=_mutation(
                queries.get("create_time_entry_by_start_end"),
                client,
                Client.create_time_entry_by_start_end,
                definitions.CREATE_TIME_ENTRY_BY_START_END_DEFINITION,
            ),
            create_user=_mutation(
                queries.get("create_user"), client, Client.create_user, definitions.CREATE_USER_DEFINITION
            ),
            update_client=_mutation(
                queries.get("update_client"),
                client,
                Client.update_client,
                definitions.UPDATE_CLIENT_DEFINITION,
            ),
            update_project=_mutation(
                queries.get("update_project"),
                client,
                Client.update_project,
                definitions.UPDATE_PROJECT_DEFINITION,
            ),
            stop_time_entry=_mutation(
                queries.get("stop_time_entry"),
                client,
                Client.stop_time_entry,
                definitions.STOP_TIME_ENTRY_DEFINITION,
            ),
            update_time_entry=_mutation(
                queries.get("update_time_entry"),
                client,
                Client.update_time_entry,
                definitions.UPDATE_TIME_ENTRY_DEFINITION,
            ),
            update_user=_mutation(
                queries.get("update_user"), client, Client.update_user, definitions.UPDATE_USER_DEFINITION
            ),
            update_contact=_mutation(
                queries.get("update_contact"),
                client,
                Client.update_contact,
                definitions.UPDATE_CONTACT_DEFINITION,
            ),
            update_company=_mutation(
                queries.get("update_company"),
                client,
                Client.update_company,
                definitions.UPDATE_COMPANY_DEFINITION,
            ),
            update_task=_mutation(
                queries.get("update_task"), client, Client.update_task, definitions.UPDATE_TASK_DEFINITION
            ),
            update_invoice=_mutation(
                queries.get("update_invoice"),
                client,
                Client.update_invoice,
                definitions.UPDATE_INVOICE_DEFINITION,
            ),
            update_expense=_mutation(
                queries.get("update_expense"),
                client,
                Client.update_expense,
                definitions.UPDATE_EXPENSE_DEFINITION,
            ),
            update_estimate=_mutation(
                queries.get("update_estimate"),
                client,
                Client.update_estimate,
                definitions.UPDATE_ESTIMATE_DEFINITION,
            ),
            delete_client=_mutation(
                queries.get("delete_client"),
                client,
                Client.delete_client,
                definitions.DELETE_CLIENT_DEFINITION,
            ),
            delete_project=_mutation(
                queries.get("delete_project"),
                client,
                Client.delete_project,
                definitions.DELETE_PROJECT_DEFINITION,
            ),
            delete_time_entry=_mutation(
                queries.get("delete_time_entry"),
                client,
                Client.delete_time_entry,
                definitions.DELETE_TIME_ENTRY_DEFINITION,
            ),
            delete_time_entry_external_reference=_mutation(
                queries.get("delete_time_entry_external_reference"),
                client,
                Client.delete_time_entry_external_reference,
                definitions.DELETE_TIME_ENTRY_EXTERNAL_REFERENCE_DEFINITION,
            ),
            delete_user=_mutation(
                queries.get("delete_user"), client, Client.delete_user, definitions.DELETE_USER_DEFINITION
            ),
            delete_contact=_mutation(
                queries.get("delete_contact"),
                client,
                Client.delete_contact,
                definitions.DELETE_CONTACT_DEFINITION,
            ),
            delete_task=_mutation(
                queries.get("delete_task"), client, Client.delete_task, definitions.DELETE_TASK_DEFINITION
            ),
            delete_invoice=_mutation(
                queries.get("delete_invoice"),
                client,
                Client.delete_invoice,
                definitions.DELETE_INVOICE_DEFINITION,
            ),
            delete_expense=_mutation(
                queries.get("delete_expense"),
                client,
                Client.delete_expense,
                definitions.DELETE_EXPENSE_DEFINITION,
            ),
            delete_estimate=_mutation(
                queries.get("delete_estimate"),
                client,
                Client.delete_estimate,
                definitions.DELETE_ESTIMATE_DEFINITION,
            ),
            list_clients=_query(
                queries.get("list_clients"), client, Client.list_clients, definitions.LIST_CLIENTS_DEFINITION
            ),
            get_client=_query(
                queries.get("get_client"), client, Client.get_client, definitions.GET_CLIENT_DEFINITION
            ),
            get_project=_query(
                queries.get("get_project"), client, Client.get_project, definitions.GET_PROJECT_DEFINITION
            ),
            get_time_entry=_query(
                queries.get("get_time_entry"),
                client,
                Client.get_time_entry,
                definitions.GET_TIME_ENTRY_DEFINITION,
            ),
            list_users=_query(
                queries.get("list_users"), client, Client.list_users, definitions.LIST_USERS_DEFINITION
            ),
            get_user=_query(
                queries.get("get_user"), client, Client.get_user, definitions.GET_USER_DEFINITION
            ),
            get_current_user=_query(
                queries.get("get_current_user"),
                client,
                Client.get_current_user,
                definitions.GET_CURRENT_USER_DEFINITION,
            ),
            list_contacts=_query(
                queries.get("list_contacts"),
                client,
                Client.list_contacts,
                definitions.LIST_CONTACTS_DEFINITION,
            ),
            get_contact=_query(
                queries.get("get_contact"), client, Client.get_contact, definitions.GET_CONTACT_DEFINITION
            ),
            get_company=_query(
                queries.get("get_company"), client, Client.get_company, definitions.GET_COMPANY_DEFINITION
            ),
            list_tasks=_query(
                queries.get("list_tasks"), client, Client.list_tasks, definitions.LIST_TASKS_DEFINITION
            ),
            get_task=_query(
                queries.get("get_task"), client, Client.get_task, definitions.GET_TASK_DEFINITION
            ),
            list_invoices=_query(
                queries.get("list_invoices"),
                client,
                Client.list_invoices,
                definitions.LIST_INVOICES_DEFINITION,
            ),
            get_invoice=_query(
                queries.get("get_invoice"), client, Client.get_invoice, definitions.GET_INVOICE_DEFINITION
            ),
            list_expenses=_query(
                queries.get("list_expenses"),
                client,
                Client.list_expenses,
                definitions.LIST_EXPENSES_DEFINITION,
            ),
            get_expense=_query(
                queries.get("get_expense"), client, Client.get_expense, definitions.GET_EXPENSE_DEFINITION
            ),
            list_estimates=_query(
                queries.get("list_estimates"),
                client,
                Client.list_estimates,
                definitions.LIST_ESTIMATES_DEFINITION,
            ),
            get_estimate=_query(
                queries.get("get_estimate"), client, Client.get_estimate, definitions.GET_ESTIMATE_DEFINITION
            ),
        )


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind every supported operation to the client and named connection."""
    if client is None:
        raise ValueError("Harvest client is required")
    return Connection(reference, client.list_projects(), client.list_time_entries(), client)


def new_connection_with_operations(
    list_projects: Query[ListProjectsInput, ProjectPage],
    list_time_entries: Query[ListTimeEntriesInput, TimeEntryPage],
    reference: ConnectionRef,
    **queries: Unpack[_AdditionalOperations],
) -> Connection:
    """Bind supplied operations. Invoking an omitted additional operation raises ValueError."""
    return Connection(reference, list_projects, list_time_entries, **queries)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load the account settings and resolve its credential for each request."""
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
