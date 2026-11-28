# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated ActiveCampaign reads with Go-compatible decisions."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol, TypeGuard, TypeVar
from urllib.parse import urlencode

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
from ._generated.definitions import (
    GET_ACCOUNT_CONTACT_DEFINITION,
    GET_ACCOUNT_DEFINITION,
    GET_CONNECTION_DEFINITION,
    GET_CONTACT_DEFINITION,
    GET_DEAL_NOTE_DEFINITION,
    GET_LIST_DEFINITION,
    GET_TAG_DEFINITION,
    LIST_ACCOUNT_CONTACTS_DEFINITION,
    LIST_ACCOUNTS_DEFINITION,
    LIST_CONNECTIONS_DEFINITION,
    LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION,
    LIST_CONTACT_TAGS_DEFINITION,
    LIST_CONTACTS_DEFINITION,
    LIST_DEAL_NOTES_DEFINITION,
    LIST_LISTS_DEFINITION,
    LIST_TAGS_DEFINITION,
)
from .models import (
    AccountContactAssociation,
    AccountContactsPage,
    AccountMetadata,
    AccountsPage,
    ConnectionMetadata,
    ConnectionsPage,
    ContactListMembership,
    ContactListMembershipsPage,
    ContactMetadata,
    ContactsPage,
    ContactTagAssociation,
    ContactTagAssociations,
    DealNoteMetadata,
    DealNotesPage,
    GetAccountContactInput,
    GetAccountInput,
    GetConnectionInput,
    GetContactInput,
    GetDealNoteInput,
    GetListInput,
    GetTagInput,
    ListAccountContactsInput,
    ListAccountsInput,
    ListConnectionsInput,
    ListContactListMembershipsInput,
    ListContactsInput,
    ListContactTagsInput,
    ListDealNotesInput,
    ListListsInput,
    ListMetadata,
    ListsPage,
    ListTagsInput,
    TagMetadata,
    TagsPage,
)

_NUMERIC_ID = re.compile(r"[0-9]{1,24}\Z")
_COUNT = re.compile(r"\+?[0-9]+\Z")
Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """One classified provider failure or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply the decision to an operation's empty output type."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _failure(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "activecampaign", operation, message))


def _reject_non_json_number(value: str) -> None:
    raise ValueError("invalid JSON number")


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation, "invalidResponse", FailureKind.PROTOCOL, "ActiveCampaign returned invalid JSON"
    ).with_empty(empty)


def _is_numeric_id(value: object) -> bool:
    return isinstance(value, str) and _NUMERIC_ID.fullmatch(value) is not None


class _Pagination(Protocol):
    @property
    def offset(self) -> int: ...

    @property
    def limit(self) -> int: ...


def _offset_and_limit(input: _Pagination) -> tuple[int, int] | None:
    if type(input.offset) is not int or type(input.limit) is not int:
        return None
    if input.offset < 0 or input.limit < 0 or input.limit > 100:
        return None
    return input.offset, input.limit or 20


class Client:
    """One redirect-safe provider transport with call-time credential resolution."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("ActiveCampaign configuration and credential source are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("ActiveCampaign response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("ActiveCampaign timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_contacts(self) -> "ListContactsOperation":
        """Bind the contact page Query."""
        return ListContactsOperation(self)

    def get_contact(self) -> "GetContactOperation":
        """Bind the contact metadata Query."""
        return GetContactOperation(self)

    def list_accounts(self) -> "ListAccountsOperation":
        """Bind the listAccounts Query to this client."""
        return ListAccountsOperation(self)

    def get_account(self) -> "GetAccountOperation":
        """Bind the getAccount Query to this client."""
        return GetAccountOperation(self)

    def list_tags(self) -> "ListTagsOperation":
        """Bind the listTags Query to this client."""
        return ListTagsOperation(self)

    def get_tag(self) -> "GetTagOperation":
        """Bind the getTag Query to this client."""
        return GetTagOperation(self)

    def list_lists(self) -> "ListListsOperation":
        """Bind the listLists Query to this client."""
        return ListListsOperation(self)

    def get_list(self) -> "GetListOperation":
        """Bind the getList Query to this client."""
        return GetListOperation(self)

    def list_deal_notes(self) -> "ListDealNotesOperation":
        """Bind the listDealNotes Query to this client."""
        return ListDealNotesOperation(self)

    def get_deal_note(self) -> "GetDealNoteOperation":
        """Bind the getDealNote Query to this client."""
        return GetDealNoteOperation(self)

    def list_account_contacts(self) -> "ListAccountContactsOperation":
        """Bind the listAccountContacts Query."""
        return ListAccountContactsOperation(self)

    def get_account_contact(self) -> "GetAccountContactOperation":
        """Bind the getAccountContact Query."""
        return GetAccountContactOperation(self)

    def list_contact_list_memberships(self) -> "ListContactListMembershipsOperation":
        """Bind the listContactListMemberships Query."""
        return ListContactListMembershipsOperation(self)

    def list_contact_tags(self) -> "ListContactTagsOperation":
        """Bind the listContactTags Query."""
        return ListContactTagsOperation(self)

    def list_connections(self) -> "ListConnectionsOperation":
        """Bind the listConnections Query."""
        return ListConnectionsOperation(self)

    def get_connection(self) -> "GetConnectionOperation":
        """Bind the getConnection Query."""
        return GetConnectionOperation(self)

    async def aclose(self) -> None:
        """Close the provider transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str, has_not_found: bool) -> Any:
        """Fetch JSON or return a classified failure without exposing provider data."""
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_key.reveal()
            if not is_header_safe_credential(token):
                raise ValueError("invalid API key")
        except (ValueError, LookupError, OSError, AttributeError):
            return _failure(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={"Accept": "application/json", "Api-Token": token},
            )
        except (httpx.HTTPError, ValueError):
            return _Outcome(
                "",
                Failure(FailureKind.TRANSPORT, "activecampaign", operation, "ActiveCampaign request failed"),
                True,
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _Outcome(
                "",
                Failure(FailureKind.TRANSPORT, "activecampaign", operation, "ActiveCampaign request failed"),
                True,
            )
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.RATE_LIMIT,
                        "activecampaign",
                        operation,
                        "ActiveCampaign rate limited the request",
                    ),
                    True,
                    retry_after,
                )
            if status == 408 or status >= 500:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.AVAILABILITY,
                        "activecampaign",
                        operation,
                        "ActiveCampaign is temporarily unavailable",
                    ),
                    True,
                    retry_after,
                )
            if status == 404 and has_not_found:
                return _failure(
                    operation, "notFound", FailureKind.NOT_FOUND, "ActiveCampaign did not find the resource"
                )
            if status != 200:
                return _failure(
                    operation,
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    f"ActiveCampaign rejected HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failure(
                    operation,
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "ActiveCampaign response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.TRANSPORT,
                        "activecampaign",
                        operation,
                        "ActiveCampaign response was interrupted",
                    ),
                    True,
                )
            try:
                return json.loads(
                    body.decode("utf-8", errors="replace"), parse_constant=_reject_non_json_number
                )
            except (ValueError, UnicodeDecodeError):
                return _failure(
                    operation, "invalidResponse", FailureKind.PROTOCOL, "ActiveCampaign returned invalid JSON"
                )
        finally:
            await response.aclose()


class ListContactsOperation:
    """List one offset-based page of contacts."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_CONTACTS_DEFINITION

    async def invoke(self, call: Call, input: ListContactsInput) -> QueryAttempt[ContactsPage]:
        """Fetch one contact page or select a Go-compatible optional branch."""
        empty = ContactsPage()
        pagination = _offset_and_limit(input) if isinstance(input, ListContactsInput) else None
        if pagination is None:
            return _failure(
                "listContacts", "defect", FailureKind.VALIDATION, "offset or limit is invalid"
            ).with_empty(empty)
        offset, limit = pagination
        response = await self.client.get(
            call, "listContacts", f"/contacts?limit={limit}&offset={offset}", False
        )
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        if not isinstance(response, dict):
            return _invalid("listContacts", empty)
        contacts = response.get("contacts")
        meta = response.get("meta")
        total = meta.get("total") if isinstance(meta, dict) else None
        if (
            not isinstance(contacts, list)
            or not isinstance(total, str)
            or _COUNT.fullmatch(total) is None
            or int(total) > (1 << 63) - 1
        ):
            return _invalid("listContacts", empty)
        if any(not _valid_contact(contact) for contact in contacts):
            return _invalid("listContacts", empty)
        output = ContactsPage(
            tuple(_contact_metadata(contact) for contact in contacts), offset, limit, int(total)
        )
        return QueryAttempt.branch_result("listed", output, Receipt())


class GetContactOperation:
    """Read one contact without embedded relationship records."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: GetContactInput) -> QueryAttempt[ContactMetadata]:
        """Fetch contact metadata after validating its numeric ID."""
        empty = ContactMetadata()
        if not isinstance(input, GetContactInput) or not _is_numeric_id(input.contact_id):
            return _failure(
                "getContact", "defect", FailureKind.VALIDATION, "contact ID must be numeric"
            ).with_empty(empty)
        response = await self.client.get(call, "getContact", f"/contacts/{input.contact_id}", True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        contact = response.get("contact") if isinstance(response, dict) else None
        if not _valid_contact(contact):
            return _invalid("getContact", empty)
        return QueryAttempt.branch_result("found", _contact_metadata(contact), Receipt())


def _valid_contact(value: object) -> TypeGuard[dict[str, Any]]:
    return (
        isinstance(value, dict)
        and _is_numeric_id(value.get("id"))
        and all(
            field not in value or isinstance(value[field], str)
            for field in ("email", "firstName", "lastName")
        )
    )


def _contact_metadata(value: dict[str, Any]) -> ContactMetadata:
    return ContactMetadata(
        value["id"],
        value.get("email", ""),
        value.get("firstName", ""),
        value.get("lastName", ""),
    )


def _record(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    return {key.lower(): item for key, item in value.items()}


def _text(record: dict[str, Any], name: str) -> str:
    value = record.get(name.lower())
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected a string")
    return value


def _required(record: dict[str, Any], name: str) -> str:
    value = _text(record, name)
    if not value:
        raise ValueError("missing metadata field")
    return value


def _identifier(record: dict[str, Any], name: str = "id") -> str:
    value = _text(record, name)
    if not _is_numeric_id(value):
        raise ValueError("invalid record ID")
    return value


def _count(text: str) -> int:
    if not re.fullmatch(r"[+-]?[0-9]+", text):
        raise ValueError("invalid count")
    digits = text.lstrip("+-").lstrip("0") or "0"
    if len(digits) > 19:
        raise ValueError("count out of range")
    count = int(digits)
    if (text.startswith("-") and count) or count > (1 << 63) - 1:
        raise ValueError("count out of range")
    return count


def _account(record: dict[str, Any]) -> AccountMetadata:
    return AccountMetadata(_identifier(record), _required(record, "name"), _text(record, "accountUrl"))


def _tag(record: dict[str, Any]) -> TagMetadata:
    if _text(record, "tagType") != "contact":
        raise ValueError("expected a contact tag")
    return TagMetadata(_identifier(record), _required(record, "tag"), _text(record, "description"), "contact")


def _mailing_list(record: dict[str, Any], *, include_counts: bool) -> ListMetadata:
    active = _text(record, "active_subscribers")
    non_deleted = _text(record, "non_deleted_subscribers")
    return ListMetadata(
        _identifier(record),
        _required(record, "name"),
        _count(active or "0") if include_counts else 0,
        _count(non_deleted or "0") if include_counts else 0,
    )


def _deal_note(record: dict[str, Any], deal_id: str = "") -> DealNoteMetadata:
    owner = _identifier(record, "relid")
    if _text(record, "reltype") != "Deal" or (deal_id and owner != deal_id):
        raise ValueError("note belongs to a different resource")
    return DealNoteMetadata(_identifier(record), owner, _required(record, "note"))


Item = TypeVar("Item")


async def _get_metadata(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    identifier: str,
    field: str,
    project: Callable[[dict[str, Any]], Output],
    empty: Output,
) -> QueryAttempt[Output]:
    if not _is_numeric_id(identifier):
        return _failure(operation, "defect", FailureKind.VALIDATION, "invalid resource ID").with_empty(empty)
    reply = await client.get(call, operation, f"/{path}/{identifier}", True)
    if isinstance(reply, _Outcome):
        return reply.with_empty(empty)
    try:
        value = project(_record(_record(reply).get(field.lower())))
    except ValueError:
        return _invalid(operation, empty)
    return QueryAttempt.branch_result("found", value, Receipt())


async def _list_metadata(
    client: Client,
    call: Call,
    operation: str,
    collection: str,
    pagination: _Pagination,
    project: Callable[[dict[str, Any]], Item],
    page: Callable[[tuple[Item, ...], int, int, int], Output],
    empty: Output,
    *,
    filters: dict[str, str] | None = None,
    provider_pagination: bool = False,
) -> QueryAttempt[Output]:
    bounds = _offset_and_limit(pagination)
    if bounds is None:
        return _failure(operation, "defect", FailureKind.VALIDATION, "invalid page selection").with_empty(
            empty
        )
    offset, limit = bounds
    parameters = dict(filters or {})
    if not provider_pagination or pagination.limit:
        parameters["limit"] = str(limit)
    if not provider_pagination or offset:
        parameters["offset"] = str(offset)
    query = urlencode(sorted(parameters.items()))
    path = f"/{collection}" + (f"?{query}" if query else "")
    reply = await client.get(call, operation, path, False)
    if isinstance(reply, _Outcome):
        return reply.with_empty(empty)
    try:
        envelope = _record(reply)
        rows = envelope.get(collection.lower())
        if not isinstance(rows, list):
            raise ValueError("missing collection")
        total = _count(_text(_record(envelope.get("meta")), "total"))
        value = page(tuple(project(_record(row)) for row in rows), offset, limit, total)
    except ValueError:
        return _invalid(operation, empty)
    return QueryAttempt.branch_result("listed", value, Receipt())


class ListAccountsOperation:
    """Read one page of accounts through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for listAccounts."""
        return LIST_ACCOUNTS_DEFINITION

    async def invoke(self, call: Call, input: ListAccountsInput) -> QueryAttempt[AccountsPage]:
        """Validate the selection and return public metadata or a classified failure."""
        return await _list_metadata(
            self.client, call, "listAccounts", "accounts", input, _account, AccountsPage, AccountsPage()
        )


class GetAccountOperation:
    """Read one account through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for getAccount."""
        return GET_ACCOUNT_DEFINITION

    async def invoke(self, call: Call, input: GetAccountInput) -> QueryAttempt[AccountMetadata]:
        """Validate the selection and return public metadata or a classified failure."""
        return await _get_metadata(
            self.client,
            call,
            "getAccount",
            "accounts",
            input.account_id,
            "account",
            _account,
            AccountMetadata(),
        )


class ListTagsOperation:
    """Read one page of tags through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for listTags."""
        return LIST_TAGS_DEFINITION

    async def invoke(self, call: Call, input: ListTagsInput) -> QueryAttempt[TagsPage]:
        """Validate the selection and return public metadata or a classified failure."""
        return await _list_metadata(self.client, call, "listTags", "tags", input, _tag, TagsPage, TagsPage())


class GetTagOperation:
    """Read one tag through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for getTag."""
        return GET_TAG_DEFINITION

    async def invoke(self, call: Call, input: GetTagInput) -> QueryAttempt[TagMetadata]:
        """Validate the selection and return public metadata or a classified failure."""
        return await _get_metadata(
            self.client, call, "getTag", "tags", input.tag_id, "tag", _tag, TagMetadata()
        )


class ListListsOperation:
    """Read one page of lists through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for listLists."""
        return LIST_LISTS_DEFINITION

    async def invoke(self, call: Call, input: ListListsInput) -> QueryAttempt[ListsPage]:
        """Validate the selection and return public metadata or a classified failure."""
        return await _list_metadata(
            self.client,
            call,
            "listLists",
            "lists",
            input,
            lambda row: _mailing_list(row, include_counts=True),
            ListsPage,
            ListsPage(),
        )


class GetListOperation:
    """Read one list through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for getList."""
        return GET_LIST_DEFINITION

    async def invoke(self, call: Call, input: GetListInput) -> QueryAttempt[ListMetadata]:
        """Validate the selection and return public metadata or a classified failure."""
        return await _get_metadata(
            self.client,
            call,
            "getList",
            "lists",
            input.list_id,
            "list",
            lambda row: _mailing_list(row, include_counts=False),
            ListMetadata(),
        )


class ListDealNotesOperation:
    """Read one page of notes through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for listDealNotes."""
        return LIST_DEAL_NOTES_DEFINITION

    async def invoke(self, call: Call, input: ListDealNotesInput) -> QueryAttempt[DealNotesPage]:
        """Validate the selection and return public metadata or a classified failure."""
        if not _is_numeric_id(input.deal_id):
            return _failure("listDealNotes", "defect", FailureKind.VALIDATION, "invalid deal ID").with_empty(
                DealNotesPage()
            )
        return await _list_metadata(
            self.client,
            call,
            "listDealNotes",
            "notes",
            input,
            lambda row: _deal_note(row, input.deal_id),
            DealNotesPage,
            DealNotesPage(),
            filters={"filters[relid]": input.deal_id, "filters[reltype]": "Deal"},
        )


class GetDealNoteOperation:
    """Read one note through the ActiveCampaign API."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract for getDealNote."""
        return GET_DEAL_NOTE_DEFINITION

    async def invoke(self, call: Call, input: GetDealNoteInput) -> QueryAttempt[DealNoteMetadata]:
        """Validate the selection and return public metadata or a classified failure."""
        return await _get_metadata(
            self.client, call, "getDealNote", "notes", input.note_id, "note", _deal_note, DealNoteMetadata()
        )


def _account_contact(row: dict[str, Any]) -> AccountContactAssociation:
    return AccountContactAssociation(
        _identifier(row), _identifier(row, "account"), _identifier(row, "contact"), _text(row, "jobTitle")
    )


def _commerce_connection(row: dict[str, Any]) -> ConnectionMetadata:
    return ConnectionMetadata(
        id=_identifier(row),
        service=_required(row, "service"),
        external_id=_required(row, "externalid"),
        name=_required(row, "name"),
        list_id=_text(row, "listId"),
    )


def _valid_connection_filter(value: str) -> bool:
    return (
        isinstance(value, str)
        and len(value.encode("utf-8")) <= 250
        and "\r" not in value
        and "\n" not in value
    )


def _contact_membership(row: dict[str, Any], owner: str) -> ContactListMembership:
    contact = _identifier(row, "contact")
    status = row.get("status")
    if type(status) is int:
        code = status
    elif isinstance(status, str):
        code = _count(status)
    else:
        raise ValueError("invalid subscription status")
    if code not in range(4) or contact != owner:
        raise ValueError("invalid contact membership")
    return ContactListMembership(_identifier(row), contact, _identifier(row, "list"), code)


def _contact_tag(row: dict[str, Any], owner: str) -> ContactTagAssociation:
    if _identifier(row, "contact") != owner:
        raise ValueError("tag belongs to a different contact")
    return ContactTagAssociation(_identifier(row), owner, _identifier(row, "tag"))


class ListAccountContactsOperation:
    """Run the listAccountContacts Query through the bound ActiveCampaign client."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_ACCOUNT_CONTACTS_DEFINITION

    async def invoke(self, call: Call, input: ListAccountContactsInput) -> QueryAttempt[AccountContactsPage]:
        """Validate the selection and return the projected result or a classified provider outcome."""
        filters = {}
        for key, value in (("filters[account]", input.account_id), ("filters[contact]", input.contact_id)):
            if value:
                if not _is_numeric_id(value):
                    return _failure(
                        "listAccountContacts",
                        "defect",
                        FailureKind.VALIDATION,
                        "invalid account or contact ID",
                    ).with_empty(AccountContactsPage())
                filters[key] = value
        return await _list_metadata(
            self.client,
            call,
            "listAccountContacts",
            "accountContacts",
            input,
            _account_contact,
            AccountContactsPage,
            AccountContactsPage(),
            filters=filters,
        )


class GetAccountContactOperation:
    """Run the getAccountContact Query through the bound ActiveCampaign client."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return GET_ACCOUNT_CONTACT_DEFINITION

    async def invoke(
        self, call: Call, input: GetAccountContactInput
    ) -> QueryAttempt[AccountContactAssociation]:
        """Validate the selection and return the projected result or a classified provider outcome."""
        return await _get_metadata(
            self.client,
            call,
            "getAccountContact",
            "accountContacts",
            input.association_id,
            "accountContact",
            _account_contact,
            AccountContactAssociation(),
        )


class ListContactListMembershipsOperation:
    """Run the listContactListMemberships Query through the bound ActiveCampaign client."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION

    async def invoke(
        self, call: Call, input: ListContactListMembershipsInput
    ) -> QueryAttempt[ContactListMembershipsPage]:
        """Validate the selection and return the projected result or a classified provider outcome."""
        empty = ContactListMembershipsPage()
        if not _is_numeric_id(input.contact_id):
            return _failure(
                "listContactListMemberships", "defect", FailureKind.VALIDATION, "invalid contact ID"
            ).with_empty(empty)
        return await _list_metadata(
            self.client,
            call,
            "listContactListMemberships",
            "contactLists",
            input,
            lambda row: _contact_membership(row, input.contact_id),
            lambda rows, offset, limit, total: ContactListMembershipsPage(
                rows, input.contact_id, offset, limit, total
            ),
            empty,
            filters={"contact": input.contact_id},
        )


class ListContactTagsOperation:
    """Run the listContactTags Query through the bound ActiveCampaign client."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_CONTACT_TAGS_DEFINITION

    async def invoke(self, call: Call, input: ListContactTagsInput) -> QueryAttempt[ContactTagAssociations]:
        """Validate the selection and return the projected result or a classified provider outcome."""
        empty = ContactTagAssociations()
        if not _is_numeric_id(input.contact_id):
            return _failure(
                "listContactTags", "defect", FailureKind.VALIDATION, "invalid contact ID"
            ).with_empty(empty)
        reply = await self.client.get(
            call, "listContactTags", f"/contacts/{input.contact_id}/contactTags", True
        )
        if isinstance(reply, _Outcome):
            return reply.with_empty(empty)
        try:
            rows = _record(reply).get("contacttags")
            if not isinstance(rows, list):
                raise ValueError("missing contact tags")
            tags = tuple(_contact_tag(_record(row), input.contact_id) for row in rows)
        except ValueError:
            return _invalid("listContactTags", empty)
        return QueryAttempt.branch_result("listed", ContactTagAssociations(input.contact_id, tags), Receipt())


class ListConnectionsOperation:
    """Run the listConnections Query through the bound ActiveCampaign client."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_CONNECTIONS_DEFINITION

    async def invoke(self, call: Call, input: ListConnectionsInput) -> QueryAttempt[ConnectionsPage]:
        """Validate the selection and return the projected result or a classified provider outcome."""
        if not _valid_connection_filter(input.service) or not _valid_connection_filter(input.external_id):
            return _failure(
                "listConnections", "defect", FailureKind.VALIDATION, "invalid service or external ID"
            ).with_empty(ConnectionsPage())
        filters = {
            key: value
            for key, value in (
                ("filters[service]", input.service),
                ("filters[externalid]", input.external_id),
            )
            if value
        }
        return await _list_metadata(
            self.client,
            call,
            "listConnections",
            "connections",
            input,
            _commerce_connection,
            lambda rows, offset, limit, total: ConnectionsPage(rows, total),
            ConnectionsPage(),
            filters=filters,
            provider_pagination=True,
        )


class GetConnectionOperation:
    """Run the getConnection Query through the bound ActiveCampaign client."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return GET_CONNECTION_DEFINITION

    async def invoke(self, call: Call, input: GetConnectionInput) -> QueryAttempt[ConnectionMetadata]:
        """Validate the selection and return the projected result or a classified provider outcome."""
        return await _get_metadata(
            self.client,
            call,
            "getConnection",
            "connections",
            input.connection_id,
            "connection",
            _commerce_connection,
            ConnectionMetadata(),
        )
