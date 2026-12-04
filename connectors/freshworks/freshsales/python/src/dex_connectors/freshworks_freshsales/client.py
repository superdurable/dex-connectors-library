# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated Freshsales CRM requests."""

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Literal, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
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

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_CONTACT_DEFINITION, LIST_CONTACT_VIEWS_DEFINITION
from .models import ContactMetadata, ContactViewMetadata, ContactViews, GetContactInput, ListContactViewsInput

if TYPE_CHECKING:
    from . import limited, mutations, queries

Output = TypeVar("Output")
USER_AGENT = "Dex Connector (https://superdurable.io)"


@dataclass(frozen=True, slots=True)
class _Outcome:
    """One classified provider failure or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply a provider decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


@dataclass(frozen=True, slots=True)
class _ProviderResponse:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: Literal["credential", "request", "interrupted", "oversized"] | None = None


def _failure(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "freshsales", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Freshsales returned invalid JSON"
    ).with_empty(empty)


class Client:
    """Resolve the Freshsales API key per call and bound provider responses."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Freshsales configuration and credential source are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Freshsales response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Freshsales timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_contact_views(self) -> "ListContactViewsOperation":
        """Bind the contact view Query."""
        return ListContactViewsOperation(self)

    def get_contact(self) -> "GetContactOperation":
        """Bind the contact metadata Query."""
        return GetContactOperation(self)

    def list_contacts(self) -> "queries.ListContactsOperation":
        """Bind the listContacts Query."""
        from .queries import ListContactsOperation

        return ListContactsOperation(self)

    def list_account_views(self) -> "queries.ListAccountViewsOperation":
        """Bind the listAccountViews Query."""
        from .queries import ListAccountViewsOperation

        return ListAccountViewsOperation(self)

    def get_account(self) -> "queries.GetAccountOperation":
        """Bind the getAccount Query."""
        from .queries import GetAccountOperation

        return GetAccountOperation(self)

    def list_accounts(self) -> "queries.ListAccountsOperation":
        """Bind the listAccounts Query."""
        from .queries import ListAccountsOperation

        return ListAccountsOperation(self)

    def list_deal_views(self) -> "queries.ListDealViewsOperation":
        """Bind the listDealViews Query."""
        from .queries import ListDealViewsOperation

        return ListDealViewsOperation(self)

    def get_deal(self) -> "queries.GetDealOperation":
        """Bind the getDeal Query."""
        from .queries import GetDealOperation

        return GetDealOperation(self)

    def list_deals(self) -> "queries.ListDealsOperation":
        """Bind the listDeals Query."""
        from .queries import ListDealsOperation

        return ListDealsOperation(self)

    def get_appointment(self) -> "queries.GetAppointmentOperation":
        """Bind the getAppointment Query."""
        from .queries import GetAppointmentOperation

        return GetAppointmentOperation(self)

    def list_appointments(self) -> "queries.ListAppointmentsOperation":
        """Bind the listAppointments Query."""
        from .queries import ListAppointmentsOperation

        return ListAppointmentsOperation(self)

    def get_sales_activity(self) -> "queries.GetSalesActivityOperation":
        """Bind the getSalesActivity Query."""
        from .queries import GetSalesActivityOperation

        return GetSalesActivityOperation(self)

    def list_sales_activities(self) -> "queries.ListSalesActivitiesOperation":
        """Bind the listSalesActivities Query."""
        from .queries import ListSalesActivitiesOperation

        return ListSalesActivitiesOperation(self)

    def update_contact(self) -> "mutations.UpdateContactOperation":
        """Bind the updateContact Mutation."""
        from .mutations import UpdateContactOperation

        return UpdateContactOperation(self)

    def delete_contact(self) -> "mutations.DeleteContactOperation":
        """Bind the deleteContact Mutation."""
        from .mutations import DeleteContactOperation

        return DeleteContactOperation(self)

    def update_account(self) -> "mutations.UpdateAccountOperation":
        """Bind the updateAccount Mutation."""
        from .mutations import UpdateAccountOperation

        return UpdateAccountOperation(self)

    def delete_account(self) -> "mutations.DeleteAccountOperation":
        """Bind the deleteAccount Mutation."""
        from .mutations import DeleteAccountOperation

        return DeleteAccountOperation(self)

    def update_deal(self) -> "mutations.UpdateDealOperation":
        """Bind the updateDeal Mutation."""
        from .mutations import UpdateDealOperation

        return UpdateDealOperation(self)

    def delete_deal(self) -> "mutations.DeleteDealOperation":
        """Bind the deleteDeal Mutation."""
        from .mutations import DeleteDealOperation

        return DeleteDealOperation(self)

    def update_note(self) -> "mutations.UpdateNoteOperation":
        """Bind the updateNote Mutation."""
        from .mutations import UpdateNoteOperation

        return UpdateNoteOperation(self)

    def delete_note(self) -> "mutations.DeleteNoteOperation":
        """Bind the deleteNote Mutation."""
        from .mutations import DeleteNoteOperation

        return DeleteNoteOperation(self)

    def update_appointment(self) -> "mutations.UpdateAppointmentOperation":
        """Bind the updateAppointment Mutation."""
        from .mutations import UpdateAppointmentOperation

        return UpdateAppointmentOperation(self)

    def delete_appointment(self) -> "mutations.DeleteAppointmentOperation":
        """Bind the deleteAppointment Mutation."""
        from .mutations import DeleteAppointmentOperation

        return DeleteAppointmentOperation(self)

    def update_sales_activity(self) -> "mutations.UpdateSalesActivityOperation":
        """Bind the updateSalesActivity Mutation."""
        from .mutations import UpdateSalesActivityOperation

        return UpdateSalesActivityOperation(self)

    def delete_sales_activity(self) -> "mutations.DeleteSalesActivityOperation":
        """Bind the deleteSalesActivity Mutation."""
        from .mutations import DeleteSalesActivityOperation

        return DeleteSalesActivityOperation(self)

    def create_contact(self) -> "limited.CreateContactOperation":
        """Bind the createContact Mutation."""
        from .limited import CreateContactOperation

        return CreateContactOperation(self)

    def create_account(self) -> "limited.CreateAccountOperation":
        """Bind the createAccount Mutation."""
        from .limited import CreateAccountOperation

        return CreateAccountOperation(self)

    def create_deal(self) -> "limited.CreateDealOperation":
        """Bind the createDeal Mutation."""
        from .limited import CreateDealOperation

        return CreateDealOperation(self)

    def create_note(self) -> "limited.CreateNoteOperation":
        """Bind the createNote Mutation."""
        from .limited import CreateNoteOperation

        return CreateNoteOperation(self)

    def create_appointment(self) -> "limited.CreateAppointmentOperation":
        """Bind the createAppointment Mutation."""
        from .limited import CreateAppointmentOperation

        return CreateAppointmentOperation(self)

    def create_sales_activity(self) -> "limited.CreateSalesActivityOperation":
        """Bind the createSalesActivity Mutation."""
        from .limited import CreateSalesActivityOperation

        return CreateSalesActivityOperation(self)

    async def aclose(self) -> None:
        """Close the transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str, has_not_found: bool) -> Any:
        """Fetch JSON or classify a provider failure without retaining its body."""
        response = await self._request(call, "GET", path)
        status = response.status
        retry_after = response.retry_after
        if response.error == "credential":
            return _failure(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if response.error == "request":
            return _Outcome(
                "", Failure(FailureKind.TRANSPORT, "freshsales", operation, "Freshsales request failed"), True
            )
        if status == 429:
            return _Outcome(
                "",
                Failure(
                    FailureKind.RATE_LIMIT, "freshsales", operation, "Freshsales rate limited the request"
                ),
                True,
                retry_after,
            )
        if status == 408 or status >= 500:
            return _Outcome(
                "",
                Failure(
                    FailureKind.AVAILABILITY, "freshsales", operation, "Freshsales is temporarily unavailable"
                ),
                True,
                retry_after,
            )
        if status == 404 and has_not_found:
            return _failure(
                operation, "notFound", FailureKind.NOT_FOUND, "Freshsales did not find the resource"
            )
        if status != 200:
            return _failure(
                operation,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Freshsales rejected HTTP {status}",
            )
        if response.error == "oversized":
            return _failure(
                operation,
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Freshsales response exceeded the configured limit",
            )
        if response.error:
            return _Outcome(
                "",
                Failure(
                    FailureKind.TRANSPORT, "freshsales", operation, "Freshsales response was interrupted"
                ),
                True,
            )
        try:
            return json.loads(response.body)
        except ValueError:
            return _failure(
                operation, "invalidResponse", FailureKind.PROTOCOL, "Freshsales returned invalid JSON"
            )

    async def _request(
        self, call: Call, method: str, path: str, payload: dict[str, object] | None = None
    ) -> _ProviderResponse:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
            if not is_header_safe_credential(api_key):
                return _ProviderResponse(error="credential")
        except (ValueError, LookupError, OSError, AttributeError):
            return _ProviderResponse(error="credential")

        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Token token=" + api_key,
                    "User-Agent": USER_AGENT,
                },
                json=payload,
            )
            response, _ = await send_traced(self.http_client, request)
        except (httpx.HTTPError, ProviderTransportError, ValueError):
            return _ProviderResponse(error="request")

        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _ProviderResponse(status, retry_after=retry_after, error="oversized")
            except ProviderTransportError:
                return _ProviderResponse(status, retry_after=retry_after, error="interrupted")
            return _ProviderResponse(status, body, retry_after)
        finally:
            await response.aclose()


class ListContactViewsOperation:
    """List Freshsales contact view IDs and names."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_CONTACT_VIEWS_DEFINITION

    async def invoke(self, call: Call, input: ListContactViewsInput) -> QueryAttempt[ContactViews]:
        """Read visible contact views or select a Go-compatible optional branch."""
        empty = ContactViews()
        response = await self.client.get(call, "listContactViews", "/contacts/filters", False)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        filters = response.get("filters") if isinstance(response, dict) else None
        if not isinstance(filters, list):
            return _invalid("listContactViews", empty)
        views = []
        for item in filters:
            if (
                not isinstance(item, dict)
                or type(item.get("id")) is not int
                or item["id"] <= 0
                or not isinstance(item.get("name"), str)
                or not item["name"]
            ):
                return _invalid("listContactViews", empty)
            views.append(ContactViewMetadata(item["id"], item["name"]))
        return QueryAttempt.branch_result("listed", ContactViews(tuple(views)), Receipt())


class GetContactOperation:
    """Read one Freshsales contact's identity."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: GetContactInput) -> QueryAttempt[ContactMetadata]:
        """Read a contact after validating its positive decimal ID."""
        empty = ContactMetadata()
        if not isinstance(input, GetContactInput) or not _valid_contact_id(input.contact_id):
            return _failure(
                "getContact",
                "defect",
                FailureKind.VALIDATION,
                "contact ID must be a positive decimal identifier",
            ).with_empty(empty)
        response = await self.client.get(call, "getContact", f"/contacts/{input.contact_id}", True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        contact = response.get("contact") if isinstance(response, dict) else None
        metadata = _contact_metadata(contact)
        if metadata is None:
            return _invalid("getContact", empty)
        return QueryAttempt.branch_result("found", metadata, Receipt())


def _valid_contact_id(contact_id: str) -> bool:
    return (
        isinstance(contact_id, str)
        and re.fullmatch(r"[0-9]+", contact_id) is not None
        and len(contact_id.lstrip("0")) <= 19
        and 0 < int(contact_id.lstrip("0") or "0") <= (1 << 63) - 1
    )


def _contact_metadata(value: Any) -> ContactMetadata | None:
    if not isinstance(value, dict) or type(value.get("id")) is not int or value["id"] <= 0:
        return None
    for key in ("first_name", "last_name", "email"):
        if value.get(key) is not None and not isinstance(value[key], str):
            return None
    return ContactMetadata(
        value["id"],
        value.get("first_name") or "",
        value.get("last_name") or "",
        value.get("email") or "",
    )
