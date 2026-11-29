# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Harvest account client, read operations, and resource deletion bindings."""

import json
import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, Generic, Protocol, TypeVar
from urllib.parse import parse_qs, unquote, urlencode, urlsplit

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from . import models
from ._generated import definitions
from ._generated.config import Config as _GeneratedConfig
from ._generated.config import Credentials as _GeneratedCredentials
from ._generated.definitions import CONNECTOR_ID as CONNECTOR_ID
from ._generated.definitions import DEFECT as DEFECT
from ._generated.definitions import INVALID_RESPONSE as INVALID_RESPONSE
from ._generated.definitions import LIST_PROJECTS_DEFINITION as LIST_PROJECTS_DEFINITION
from ._generated.definitions import LIST_PROJECTS_OPERATION_ID as LIST_PROJECTS_OPERATION_ID
from ._generated.definitions import LIST_TIME_ENTRIES_DEFINITION as LIST_TIME_ENTRIES_DEFINITION
from ._generated.definitions import LIST_TIME_ENTRIES_OPERATION_ID as LIST_TIME_ENTRIES_OPERATION_ID
from ._generated.definitions import LISTED as LISTED
from ._generated.definitions import PROVIDER_REJECTED as PROVIDER_REJECTED
from ._provider_json import provider_fields as _provider_fields
from ._provider_json import reject_nonfinite_json_number
from .creations import HarvestCreation
from .deletions import HarvestDeletion
from .models import (
    ListProjectsInput,
    ListTimeEntriesInput,
    ProjectPage,
    TimeEntryPage,
)
from .updates import HarvestTimerStop, HarvestUpdate
from .updates import is_harvest_date as _is_harvest_date

_DEFAULT_BASE_URL = "https://api.harvestapp.com/v2"
_DEFAULT_TIMEOUT_SECONDS = 30
_DEFAULT_MAX_RESPONSE_BYTES = 4_194_304
_DECIMAL_ID = re.compile(r"[1-9][0-9]{0,18}")
_SAFE_KEY = re.compile(r"[A-Za-z0-9_-]{1,128}")

Input = TypeVar("Input")
Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class Config(_GeneratedConfig):
    """Harvest settings; account_id is required, other zero or blank values use manifest defaults."""

    account_id: str = ""


class Credentials(_GeneratedCredentials):
    """Harvest personal access token, resolved anew for every provider attempt."""

    __slots__ = ()


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Harvest configuration is required")
        if credentials is None:
            raise ValueError("Harvest credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Harvest timeout and max response bytes must be positive")
        if not isinstance(config.account_id, str) or _DECIMAL_ID.fullmatch(config.account_id) is None:
            raise ValueError("Harvest accountId must be a decimal ID")
        self.account_id = config.account_id
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_projects(self) -> "ListProjectsOperation":
        """Bind the project page Query to this client."""
        return ListProjectsOperation(self)

    def list_time_entries(self) -> "ListTimeEntriesOperation":
        """Bind the time entry page Query to this client."""
        return ListTimeEntriesOperation(self)

    def list_clients(self) -> "HarvestQuery[models.ListClientsInput, models.ClientPage]":
        """Bind the listClients Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.LIST_CLIENTS_DEFINITION,
            models.ListClientsInput,
            models.ClientPage,
            lambda input: _list_path("/clients", input),
            _decode_client_page,
            "listed",
            "providerRejected",
        )

    def get_client(self) -> "HarvestQuery[models.GetClientInput, models.ClientRecord]":
        """Bind the getClient Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_CLIENT_DEFINITION,
            models.GetClientInput,
            models.ClientRecord,
            lambda input: _record_path("/clients", input.id),
            _decode_client_record,
            "found",
            "notFound",
        )

    def get_project(self) -> "HarvestQuery[models.GetProjectInput, models.Project]":
        """Bind the getProject Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_PROJECT_DEFINITION,
            models.GetProjectInput,
            models.Project,
            lambda input: _record_path("/projects", input.id),
            _decode_project,
            "found",
            "notFound",
        )

    def get_time_entry(self) -> "HarvestQuery[models.GetTimeEntryInput, models.TimeEntry]":
        """Bind the getTimeEntry Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_TIME_ENTRY_DEFINITION,
            models.GetTimeEntryInput,
            models.TimeEntry,
            lambda input: _record_path("/time_entries", input.id),
            _decode_time_entry,
            "found",
            "notFound",
        )

    def list_users(self) -> "HarvestQuery[models.ListUsersInput, models.UserPage]":
        """Bind the listUsers Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.LIST_USERS_DEFINITION,
            models.ListUsersInput,
            models.UserPage,
            lambda input: _list_path("/users", input),
            _decode_user_page,
            "listed",
            "providerRejected",
        )

    def get_user(self) -> "HarvestQuery[models.GetUserInput, models.UserRecord]":
        """Bind the getUser Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_USER_DEFINITION,
            models.GetUserInput,
            models.UserRecord,
            lambda input: _record_path("/users", input.id),
            _decode_user_record,
            "found",
            "notFound",
        )

    def get_current_user(self) -> "HarvestQuery[models.GetCurrentUserInput, models.UserRecord]":
        """Bind the getCurrentUser Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_CURRENT_USER_DEFINITION,
            models.GetCurrentUserInput,
            models.UserRecord,
            lambda _: "/users/me",
            _decode_user_record,
            "found",
            "providerRejected",
        )

    def list_contacts(self) -> "HarvestQuery[models.ListContactsInput, models.ContactPage]":
        """Bind the listContacts Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.LIST_CONTACTS_DEFINITION,
            models.ListContactsInput,
            models.ContactPage,
            lambda input: _list_path("/contacts", input),
            _decode_contact_page,
            "listed",
            "providerRejected",
        )

    def get_contact(self) -> "HarvestQuery[models.GetContactInput, models.ContactRecord]":
        """Bind the getContact Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_CONTACT_DEFINITION,
            models.GetContactInput,
            models.ContactRecord,
            lambda input: _record_path("/contacts", input.id),
            _decode_contact_record,
            "found",
            "notFound",
        )

    def get_company(self) -> "HarvestQuery[models.GetCompanyInput, models.CompanyRecord]":
        """Bind the getCompany Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_COMPANY_DEFINITION,
            models.GetCompanyInput,
            models.CompanyRecord,
            lambda _: "/company",
            _decode_company_record,
            "found",
            "providerRejected",
        )

    def list_tasks(self) -> "HarvestQuery[models.ListTasksInput, models.TaskPage]":
        """Bind the listTasks Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.LIST_TASKS_DEFINITION,
            models.ListTasksInput,
            models.TaskPage,
            lambda input: _list_path("/tasks", input),
            _decode_task_page,
            "listed",
            "providerRejected",
        )

    def get_task(self) -> "HarvestQuery[models.GetTaskInput, models.TaskRecord]":
        """Bind the getTask Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_TASK_DEFINITION,
            models.GetTaskInput,
            models.TaskRecord,
            lambda input: _record_path("/tasks", input.id),
            _decode_task_record,
            "found",
            "notFound",
        )

    def list_invoices(self) -> "HarvestQuery[models.ListInvoicesInput, models.InvoicePage]":
        """Bind the listInvoices Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.LIST_INVOICES_DEFINITION,
            models.ListInvoicesInput,
            models.InvoicePage,
            lambda input: _list_path("/invoices", input),
            _decode_invoice_page,
            "listed",
            "providerRejected",
        )

    def get_invoice(self) -> "HarvestQuery[models.GetInvoiceInput, models.InvoiceRecord]":
        """Bind the getInvoice Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_INVOICE_DEFINITION,
            models.GetInvoiceInput,
            models.InvoiceRecord,
            lambda input: _record_path("/invoices", input.id),
            _decode_invoice_record,
            "found",
            "notFound",
        )

    def list_expenses(self) -> "HarvestQuery[models.ListExpensesInput, models.ExpensePage]":
        """Bind the listExpenses Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.LIST_EXPENSES_DEFINITION,
            models.ListExpensesInput,
            models.ExpensePage,
            lambda input: _list_path("/expenses", input),
            _decode_expense_page,
            "listed",
            "providerRejected",
        )

    def get_expense(self) -> "HarvestQuery[models.GetExpenseInput, models.ExpenseRecord]":
        """Bind the getExpense Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_EXPENSE_DEFINITION,
            models.GetExpenseInput,
            models.ExpenseRecord,
            lambda input: _record_path("/expenses", input.id),
            _decode_expense_record,
            "found",
            "notFound",
        )

    def list_estimates(self) -> "HarvestQuery[models.ListEstimatesInput, models.EstimatePage]":
        """Bind the listEstimates Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.LIST_ESTIMATES_DEFINITION,
            models.ListEstimatesInput,
            models.EstimatePage,
            lambda input: _list_path("/estimates", input),
            _decode_estimate_page,
            "listed",
            "providerRejected",
        )

    def get_estimate(self) -> "HarvestQuery[models.GetEstimateInput, models.EstimateRecord]":
        """Bind the getEstimate Query to the configured Harvest account."""
        return HarvestQuery(
            self,
            definitions.GET_ESTIMATE_DEFINITION,
            models.GetEstimateInput,
            models.EstimateRecord,
            lambda input: _record_path("/estimates", input.id),
            _decode_estimate_record,
            "found",
            "notFound",
        )

    def create_client(self) -> HarvestCreation[models.CreateClientInput, models.ClientRecord]:
        """Create a Harvest client within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_CLIENT_DEFINITION,
            "/clients",
            models.CreateClientInput,
            models.ClientRecord,
            _decode_client_record,
        )

    def create_contact(self) -> HarvestCreation[models.CreateContactInput, models.ContactRecord]:
        """Create a Harvest contact within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_CONTACT_DEFINITION,
            "/contacts",
            models.CreateContactInput,
            models.ContactRecord,
            _decode_contact_record,
        )

    def create_estimate(self) -> HarvestCreation[models.CreateEstimateInput, models.EstimateRecord]:
        """Create a Harvest estimate within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_ESTIMATE_DEFINITION,
            "/estimates",
            models.CreateEstimateInput,
            models.EstimateRecord,
            _decode_estimate_record,
        )

    def create_expense(self) -> HarvestCreation[models.CreateExpenseInput, models.ExpenseRecord]:
        """Create a Harvest expense within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_EXPENSE_DEFINITION,
            "/expenses",
            models.CreateExpenseInput,
            models.ExpenseRecord,
            _decode_expense_record,
        )

    def create_invoice(self) -> HarvestCreation[models.CreateInvoiceInput, models.InvoiceRecord]:
        """Create a Harvest invoice within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_INVOICE_DEFINITION,
            "/invoices",
            models.CreateInvoiceInput,
            models.InvoiceRecord,
            _decode_invoice_record,
        )

    def create_project(self) -> HarvestCreation[models.CreateProjectInput, models.Project]:
        """Create a Harvest project within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_PROJECT_DEFINITION,
            "/projects",
            models.CreateProjectInput,
            models.Project,
            _decode_project,
        )

    def create_task(self) -> HarvestCreation[models.CreateTaskInput, models.TaskRecord]:
        """Create a Harvest task within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_TASK_DEFINITION,
            "/tasks",
            models.CreateTaskInput,
            models.TaskRecord,
            _decode_task_record,
        )

    def create_time_entry_by_duration(
        self,
    ) -> HarvestCreation[models.CreateTimeEntryByDurationInput, models.TimeEntry]:
        """Create a Harvest time entry by duration within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_TIME_ENTRY_BY_DURATION_DEFINITION,
            "/time_entries",
            models.CreateTimeEntryByDurationInput,
            models.TimeEntry,
            _decode_time_entry,
        )

    def create_time_entry_by_start_end(
        self,
    ) -> HarvestCreation[models.CreateTimeEntryByStartEndInput, models.TimeEntry]:
        """Create a Harvest time entry by start end within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_TIME_ENTRY_BY_START_END_DEFINITION,
            "/time_entries",
            models.CreateTimeEntryByStartEndInput,
            models.TimeEntry,
            _decode_time_entry,
        )

    def create_user(self) -> HarvestCreation[models.CreateUserInput, models.UserRecord]:
        """Create a Harvest user within the Step's send budget."""
        return HarvestCreation(
            self,
            definitions.CREATE_USER_DEFINITION,
            "/users",
            models.CreateUserInput,
            models.UserRecord,
            _decode_user_record,
        )

    def update_client(self) -> HarvestUpdate[models.UpdateClientInput, models.ClientRecord]:
        """Set the supplied fields on the selected Harvest client."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_CLIENT_DEFINITION,
            "/clients",
            models.UpdateClientInput,
            models.ClientRecord,
            _decode_client_record,
        )

    def update_project(self) -> HarvestUpdate[models.UpdateProjectInput, models.Project]:
        """Set the supplied fields on the selected Harvest project."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_PROJECT_DEFINITION,
            "/projects",
            models.UpdateProjectInput,
            models.Project,
            _decode_project,
        )

    def stop_time_entry(self) -> HarvestTimerStop:
        """Stop the selected timer and confirm its state on subsequent attempts."""
        return HarvestTimerStop(
            self,
            definitions.STOP_TIME_ENTRY_DEFINITION,
            "/time_entries",
            models.TimeEntryActionInput,
            models.TimeEntry,
            _decode_time_entry,
        )

    def update_time_entry(self) -> HarvestUpdate[models.UpdateTimeEntryInput, models.TimeEntry]:
        """Set the supplied fields on the selected Harvest time entry."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_TIME_ENTRY_DEFINITION,
            "/time_entries",
            models.UpdateTimeEntryInput,
            models.TimeEntry,
            _decode_time_entry,
        )

    def update_user(self) -> HarvestUpdate[models.UpdateUserInput, models.UserRecord]:
        """Set the supplied fields on the selected Harvest user."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_USER_DEFINITION,
            "/users",
            models.UpdateUserInput,
            models.UserRecord,
            _decode_user_record,
        )

    def update_contact(self) -> HarvestUpdate[models.UpdateContactInput, models.ContactRecord]:
        """Set the supplied fields on the selected Harvest contact."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_CONTACT_DEFINITION,
            "/contacts",
            models.UpdateContactInput,
            models.ContactRecord,
            _decode_contact_record,
        )

    def update_company(self) -> HarvestUpdate[models.UpdateCompanyInput, models.CompanyRecord]:
        """Set the supplied fields on the selected Harvest company."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_COMPANY_DEFINITION,
            "/company",
            models.UpdateCompanyInput,
            models.CompanyRecord,
            _decode_company_record,
        )

    def update_task(self) -> HarvestUpdate[models.UpdateTaskInput, models.TaskRecord]:
        """Set the supplied fields on the selected Harvest task."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_TASK_DEFINITION,
            "/tasks",
            models.UpdateTaskInput,
            models.TaskRecord,
            _decode_task_record,
        )

    def update_invoice(self) -> HarvestUpdate[models.UpdateInvoiceInput, models.InvoiceRecord]:
        """Set the supplied fields on the selected Harvest invoice."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_INVOICE_DEFINITION,
            "/invoices",
            models.UpdateInvoiceInput,
            models.InvoiceRecord,
            _decode_invoice_record,
        )

    def update_expense(self) -> HarvestUpdate[models.UpdateExpenseInput, models.ExpenseRecord]:
        """Set the supplied fields on the selected Harvest expense."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_EXPENSE_DEFINITION,
            "/expenses",
            models.UpdateExpenseInput,
            models.ExpenseRecord,
            _decode_expense_record,
        )

    def update_estimate(self) -> HarvestUpdate[models.UpdateEstimateInput, models.EstimateRecord]:
        """Set the supplied fields on the selected Harvest estimate."""
        return HarvestUpdate(
            self,
            definitions.UPDATE_ESTIMATE_DEFINITION,
            "/estimates",
            models.UpdateEstimateInput,
            models.EstimateRecord,
            _decode_estimate_record,
        )

    def delete_client(self) -> HarvestDeletion[models.DeleteClientInput, models.DeletedClient]:
        """Delete the selected Harvest client."""
        return HarvestDeletion(
            self, definitions.DELETE_CLIENT_DEFINITION, "/clients", "", models.DeletedClient
        )

    def delete_project(self) -> HarvestDeletion[models.DeleteProjectInput, models.DeletedProject]:
        """Delete the selected Harvest project."""
        return HarvestDeletion(
            self, definitions.DELETE_PROJECT_DEFINITION, "/projects", "", models.DeletedProject
        )

    def delete_time_entry(self) -> HarvestDeletion[models.DeleteTimeEntryInput, models.DeletedTimeEntry]:
        """Delete the selected Harvest time entry."""
        return HarvestDeletion(
            self, definitions.DELETE_TIME_ENTRY_DEFINITION, "/time_entries", "", models.DeletedTimeEntry
        )

    def delete_time_entry_external_reference(
        self,
    ) -> HarvestDeletion[models.DeleteTimeEntryInput, models.DeletedTimeEntryExternalReference]:
        """Delete the selected Harvest time entry external reference."""
        return HarvestDeletion(
            self,
            definitions.DELETE_TIME_ENTRY_EXTERNAL_REFERENCE_DEFINITION,
            "/time_entries",
            "/external_reference",
            models.DeletedTimeEntryExternalReference,
        )

    def delete_user(self) -> HarvestDeletion[models.DeleteUserInput, models.DeletedUser]:
        """Delete the selected Harvest user."""
        return HarvestDeletion(self, definitions.DELETE_USER_DEFINITION, "/users", "", models.DeletedUser)

    def delete_contact(self) -> HarvestDeletion[models.DeleteContactInput, models.DeletedContact]:
        """Delete the selected Harvest contact."""
        return HarvestDeletion(
            self, definitions.DELETE_CONTACT_DEFINITION, "/contacts", "", models.DeletedContact
        )

    def delete_task(self) -> HarvestDeletion[models.DeleteTaskInput, models.DeletedTask]:
        """Delete the selected Harvest task."""
        return HarvestDeletion(self, definitions.DELETE_TASK_DEFINITION, "/tasks", "", models.DeletedTask)

    def delete_invoice(self) -> HarvestDeletion[models.DeleteInvoiceInput, models.DeletedInvoice]:
        """Delete the selected Harvest invoice."""
        return HarvestDeletion(
            self, definitions.DELETE_INVOICE_DEFINITION, "/invoices", "", models.DeletedInvoice
        )

    def delete_expense(self) -> HarvestDeletion[models.DeleteExpenseInput, models.DeletedExpense]:
        """Delete the selected Harvest expense."""
        return HarvestDeletion(
            self, definitions.DELETE_EXPENSE_DEFINITION, "/expenses", "", models.DeletedExpense
        )

    def delete_estimate(self) -> HarvestDeletion[models.DeleteEstimateInput, models.DeletedEstimate]:
        """Delete the selected Harvest estimate."""
        return HarvestDeletion(
            self, definitions.DELETE_ESTIMATE_DEFINITION, "/estimates", "", models.DeletedEstimate
        )

    def _account_headers(self, key: str) -> dict[str, str]:
        """Build the account and authorization headers for one provider request."""
        return {
            "Accept": "application/json",
            "Authorization": "Bearer " + key,
            "Harvest-Account-Id": self.account_id,
            "User-Agent": "superdurable-harvest-connector",
        }

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def invoke_get(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        success: str,
        not_found: str,
        decode: Callable[[Any], Output],
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go invokeGet helper."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        key = credentials.api_key.reveal()
        if not key or not is_header_safe_credential(key):
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        try:
            request = self.http_client.build_request(
                "GET", self.base_url + path, headers=self._account_headers(key)
            )
        except (httpx.HTTPError, ValueError):
            return _failed(operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "request cannot be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, "provider request failed", 0)
        try:
            status = response.status_code
            if status != 200:
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                if status == 429:
                    return _retry(operation, FailureKind.RATE_LIMIT, "provider rate limit", retry_after)
                if status in (408, 409) or status >= 500:
                    return _retry(
                        operation, FailureKind.AVAILABILITY, "provider temporarily unavailable", retry_after
                    )
                if status == 404 and not_found != PROVIDER_REJECTED:
                    return _failed(
                        operation, not_found, empty, FailureKind.NOT_FOUND, "provider resource was not found"
                    )
                if status == 401:
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHENTICATION,
                        "provider rejected the API key",
                    )
                if status == 403:
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHORIZATION,
                        "provider denied the request",
                    )
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
            try:
                value = decode(
                    json.loads(
                        body.decode("utf-8", errors="replace"),
                        object_hook=_provider_fields,
                        parse_constant=reject_nonfinite_json_number,
                    )
                )
            except (ValueError, TypeError, OverflowError, RecursionError):
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.PROTOCOL,
                    "provider returned unusable JSON",
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class HarvestQuery(Generic[Input, Output]):
    """Bound read operation using the manifest branches and call-time credentials."""

    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        input_type: type[Input],
        output_type: type[Output],
        path: Callable[[Input], str],
        decode: Callable[[Any], Output],
        success: str,
        not_found: str,
    ) -> None:
        self._client = client
        self._definition = definition
        self._input_type = input_type
        self._output_type = output_type
        self._path = path
        self._decode = decode
        self._success = success
        self._not_found = not_found

    def definition(self) -> QueryDefinition:
        """Return the manifest Query definition."""
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Read one record or one page and classify the provider outcome."""
        operation = self._definition.operation.operation_id
        empty = self._output_type()
        try:
            if not isinstance(input, self._input_type):
                raise ValueError("unexpected Harvest query input")
            path = self._path(input)
        except ValueError as error:
            return _failed(operation, DEFECT, empty, FailureKind.VALIDATION, str(error))
        return await self._client.invoke_get(
            call, operation, path, empty, self._success, self._not_found, self._decode
        )


class ListProjectsOperation:
    """Read one cursor page of Harvest projects."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Harvest client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_PROJECTS_DEFINITION

    async def invoke(self, call: Call, input: ListProjectsInput) -> QueryAttempt[ProjectPage]:
        """Validate the page, read once, then select a branch or safe retry."""
        operation = LIST_PROJECTS_OPERATION_ID
        if not isinstance(input, ListProjectsInput):
            return _failed(operation, DEFECT, ProjectPage(), FailureKind.VALIDATION, "page input is invalid")
        problem = _page_problem(input.cursor, input.per_page)
        if problem:
            return _failed(operation, DEFECT, ProjectPage(), FailureKind.VALIDATION, problem)
        return await self.client.invoke_get(
            call,
            operation,
            _page_path("/projects", input.cursor, input.per_page),
            ProjectPage(),
            LISTED,
            PROVIDER_REJECTED,
            _decode_project_page,
        )


class ListTimeEntriesOperation:
    """Read one cursor page of Harvest time entries."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Harvest client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_TIME_ENTRIES_DEFINITION

    async def invoke(self, call: Call, input: ListTimeEntriesInput) -> QueryAttempt[TimeEntryPage]:
        """Validate the page, read once, then select a branch or safe retry."""
        operation = LIST_TIME_ENTRIES_OPERATION_ID
        if not isinstance(input, ListTimeEntriesInput):
            return _failed(
                operation, DEFECT, TimeEntryPage(), FailureKind.VALIDATION, "page input is invalid"
            )
        problem = _page_problem(input.cursor, input.per_page)
        if problem:
            return _failed(operation, DEFECT, TimeEntryPage(), FailureKind.VALIDATION, problem)
        return await self.client.invoke_get(
            call,
            operation,
            _page_path("/time_entries", input.cursor, input.per_page),
            TimeEntryPage(),
            LISTED,
            PROVIDER_REJECTED,
            _decode_time_entry_page,
        )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _page_problem(cursor: object, per_page: object) -> str:
    if type(per_page) is not int or not 0 <= per_page <= 2000:
        return "perPage must be 1 to 2000 or zero"
    if not isinstance(cursor, str) or (cursor and _SAFE_KEY.fullmatch(cursor) is None):
        return "cursor is invalid"
    return ""


def _page_path(path: str, cursor: str, per_page: int) -> str:
    parameters = {"per_page": str(per_page or 100)}
    if cursor:
        parameters["cursor"] = cursor
    return path + "?" + urlencode(sorted(parameters.items()))


def _next_cursor(document: dict[str, Any], path: str) -> str:
    links = document.get("links")
    if links is None:
        return ""
    if not isinstance(links, dict):
        raise ValueError
    next_url = links.get("next")
    if next_url is None or next_url == "":
        return ""
    if not isinstance(next_url, str):
        raise ValueError
    parsed = urlsplit(next_url)
    if (
        parsed.scheme != "https"
        or parsed.netloc != "api.harvestapp.com"
        or unquote(parsed.path) != "/v2" + path
        or parsed.fragment
    ):
        raise ValueError
    cursor = parse_qs(parsed.query, keep_blank_values=True).get("cursor", [""])[0]
    if _SAFE_KEY.fullmatch(cursor) is None:
        raise ValueError
    return cursor


def _record_path(path: str, identifier: int) -> str:
    if type(identifier) is not int or not 0 < identifier < 1 << 63:
        raise ValueError("Harvest ID must be positive")
    return f"{path}/{identifier}"


class _PageInput(Protocol):
    @property
    def cursor(self) -> str: ...
    @property
    def per_page(self) -> int: ...


_INVOICE_STATES = {"draft", "open", "paid", "closed"}
_ESTIMATE_STATES = {"draft", "sent", "accepted", "declined"}


def _list_path(path: str, input: _PageInput) -> str:
    problem = _page_problem(input.cursor, input.per_page)
    if problem:
        raise ValueError(problem)
    route = _page_path(path, input.cursor, input.per_page)
    filters: dict[str, str] = {}
    if isinstance(
        input,
        (
            models.ListInvoicesInput,
            models.ListContactsInput,
            models.ListEstimatesInput,
            models.ListExpensesInput,
        ),
    ):
        name, identifier = (
            ("project_id", input.project_id)
            if isinstance(input, models.ListExpensesInput)
            else ("client_id", input.client_id)
        )
        if type(identifier) is not int or not 0 <= identifier < 1 << 63:
            raise ValueError("Harvest filter ID must be nonnegative")
        if identifier:
            filters[name] = str(identifier)
    if isinstance(input, (models.ListInvoicesInput, models.ListEstimatesInput)) and input.state:
        allowed = _INVOICE_STATES if isinstance(input, models.ListInvoicesInput) else _ESTIMATE_STATES
        if input.state not in allowed:
            raise ValueError("invalid Harvest state filter")
        filters["state"] = input.state
    if isinstance(input, models.ListTasksInput) and input.is_active is not None:
        if not isinstance(input.is_active, bool):
            raise ValueError("invalid Harvest activity filter")
        filters["is_active"] = str(input.is_active).lower()
    return route + ("&" + urlencode(filters) if filters else "")


def _page_records(
    document: Any, collection: str, decode: Callable[[Any], Output]
) -> tuple[tuple[Output, ...], str]:
    fields = _object(document)
    rows = fields.get(collection)
    if not isinstance(rows, list):
        raise ValueError("missing Harvest page collection")
    return tuple(map(decode, rows)), _next_cursor(fields, "/" + collection)


def _decode_company_record(document: Any) -> models.CompanyRecord:
    row = _object(document)
    value = models.CompanyRecord(
        name=_string(row, "name"),
        full_domain=_string(row, "full_domain"),
        is_active=_boolean(row, "is_active"),
        wants_timestamp_timers=_boolean(row, "wants_timestamp_timers"),
        weekly_capacity_seconds=_integer(row, "weekly_capacity"),
    )
    if not (value.name != "" and value.full_domain != "" and value.weekly_capacity_seconds >= 0):
        raise ValueError("invalid Harvest company record")
    return value


def _decode_client_record(document: Any, *, detail: bool = True) -> models.ClientRecord:
    row = _object(document)
    value = models.ClientRecord(
        id=_integer(row, "id"),
        name=_string(row, "name"),
        is_active=_boolean(row, "is_active"),
        address=_string(row, "address"),
        currency=_string(row, "currency"),
    )
    if detail and not (value.id > 0 and value.name != ""):
        raise ValueError("invalid Harvest client record")
    return value


def _decode_client_page(document: Any) -> models.ClientPage:
    rows, cursor = _page_records(document, "clients", lambda row: _decode_client_record(row, detail=False))
    return models.ClientPage(rows, cursor)


def _decode_contact_record(document: Any) -> models.ContactRecord:
    row = _object(document)
    value = models.ContactRecord(
        id=_integer(row, "id"),
        client_id=_integer(_object(row.get("client")), "id"),
        first_name=_string(row, "first_name"),
        last_name=_string(row, "last_name"),
        email=_string(row, "email"),
    )
    if not (value.id > 0 and value.client_id > 0 and value.first_name != "" and value.last_name != ""):
        raise ValueError("invalid Harvest contact record")
    return value


def _decode_contact_page(document: Any) -> models.ContactPage:
    rows, cursor = _page_records(document, "contacts", _decode_contact_record)
    return models.ContactPage(rows, cursor)


def _decode_task_record(document: Any) -> models.TaskRecord:
    row = _object(document)
    value = models.TaskRecord(
        id=_integer(row, "id"),
        name=_string(row, "name"),
        billable_by_default=_boolean(row, "billable_by_default"),
        default_hourly_rate=_number(row, "default_hourly_rate"),
        is_default=_boolean(row, "is_default"),
        is_active=_boolean(row, "is_active"),
    )
    if not (value.id > 0 and value.name != "" and value.default_hourly_rate >= 0):
        raise ValueError("invalid Harvest task record")
    return value


def _decode_task_page(document: Any) -> models.TaskPage:
    rows, cursor = _page_records(document, "tasks", _decode_task_record)
    return models.TaskPage(rows, cursor)


def _decode_invoice_record(document: Any) -> models.InvoiceRecord:
    row = _object(document)
    value = models.InvoiceRecord(
        id=_integer(row, "id"),
        client_id=_integer(_object(row.get("client")), "id"),
        number=_string(row, "number"),
        subject=_string(row, "subject"),
        state=_string(row, "state"),
        amount=_number(row, "amount"),
        due_amount=_number(row, "due_amount"),
        issue_date=_string(row, "issue_date"),
        due_date=_string(row, "due_date"),
    )
    if not (value.id > 0 and value.client_id > 0 and value.state in _INVOICE_STATES):
        raise ValueError("invalid Harvest invoice record")
    return value


def _decode_invoice_page(document: Any) -> models.InvoicePage:
    rows, cursor = _page_records(document, "invoices", _decode_invoice_record)
    return models.InvoicePage(rows, cursor)


def _decode_expense_record(document: Any) -> models.ExpenseRecord:
    row = _object(document)
    value = models.ExpenseRecord(
        id=_integer(row, "id"),
        project_id=_integer(_object(row.get("project")), "id"),
        category_id=_integer(_object(row.get("expense_category")), "id"),
        notes=_string(row, "notes"),
        total_cost=_number(row, "total_cost"),
        spent_date=_string(row, "spent_date"),
        billable=_boolean(row, "billable"),
    )
    if not (
        value.id > 0 and value.project_id > 0 and value.category_id > 0 and _is_harvest_date(value.spent_date)
    ):
        raise ValueError("invalid Harvest expense record")
    return value


def _decode_expense_page(document: Any) -> models.ExpensePage:
    rows, cursor = _page_records(document, "expenses", _decode_expense_record)
    return models.ExpensePage(rows, cursor)


def _decode_estimate_record(document: Any) -> models.EstimateRecord:
    row = _object(document)
    value = models.EstimateRecord(
        id=_integer(row, "id"),
        client_id=_integer(_object(row.get("client")), "id"),
        number=_string(row, "number"),
        subject=_string(row, "subject"),
        state=_string(row, "state"),
        amount=_number(row, "amount"),
        issue_date=_string(row, "issue_date"),
    )
    if not (value.id > 0 and value.client_id > 0 and value.state in _ESTIMATE_STATES):
        raise ValueError("invalid Harvest estimate record")
    return value


def _decode_estimate_page(document: Any) -> models.EstimatePage:
    rows, cursor = _page_records(document, "estimates", _decode_estimate_record)
    return models.EstimatePage(rows, cursor)


def _decode_user_record(document: Any, *, detail: bool = True) -> models.UserRecord:
    row = _object(document)
    value = models.UserRecord(
        id=_integer(row, "id"),
        first_name=_string(row, "first_name"),
        last_name=_string(row, "last_name"),
        email=_string(row, "email"),
        is_active=_boolean(row, "is_active"),
    )
    if value.id <= 0:
        raise ValueError("missing Harvest user ID")
    if detail and not (
        value.id > 0 and value.first_name != "" and value.last_name != "" and value.email != ""
    ):
        raise ValueError("invalid Harvest user record")
    return value


def _decode_user_page(document: Any) -> models.UserPage:
    rows, cursor = _page_records(document, "users", lambda row: _decode_user_record(row, detail=False))
    return models.UserPage(rows, cursor)


def _decode_project(document: Any, *, detail: bool = True) -> models.Project:
    row = _object(document)
    value = models.Project(
        id=_integer(row, "id"),
        name=_string(row, "name"),
        is_active=_boolean(row, "is_active"),
    )
    if detail and not (value.id > 0 and value.name != ""):
        raise ValueError("invalid Harvest project")
    return value


def _decode_project_page(document: Any) -> models.ProjectPage:
    rows, cursor = _page_records(document, "projects", lambda row: _decode_project(row, detail=False))
    return models.ProjectPage(rows, cursor)


def _decode_time_entry(document: Any, *, detail: bool = True) -> models.TimeEntry:
    row = _object(document)
    value = models.TimeEntry(
        id=_integer(row, "id"),
        project=models.TimeEntryProject(_integer(_object(row.get("project")), "id")),
        hours=_number(row, "hours"),
        spent_date=_string(row, "spent_date"),
    )
    if detail and not (value.id > 0 and value.project.id > 0 and _is_harvest_date(value.spent_date)):
        raise ValueError("invalid Harvest time entry")
    return value


def _decode_time_entry_page(document: Any) -> models.TimeEntryPage:
    rows, cursor = _page_records(document, "time_entries", lambda row: _decode_time_entry(row, detail=False))
    return models.TimeEntryPage(rows, cursor)


def _object(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError
    return value


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _integer(document: dict[str, Any], name: str) -> int:
    value = document.get(name)
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError
    return value


def _number(document: dict[str, Any], name: str) -> float:
    value = document.get(name)
    if value is None:
        return 0.0
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError
    return float(value)


def _boolean(document: dict[str, Any], name: str) -> bool:
    value = document.get(name)
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError
    return value
