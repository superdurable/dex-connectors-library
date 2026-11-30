# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated ActiveCampaign operations with Go-compatible decisions."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from ipaddress import ip_address
from typing import Any, Protocol, TypeGuard, TypeVar
from urllib.parse import urlencode, urlsplit

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    APPLY_TAG_TO_CONTACT_DEFINITION,
    CREATE_ACCOUNT_CONTACT_DEFINITION,
    CREATE_ACCOUNT_DEFINITION,
    CREATE_CONNECTION_DEFINITION,
    CREATE_DEAL_DEFINITION,
    CREATE_DEAL_NOTE_DEFINITION,
    CREATE_ECOMMERCE_CUSTOMER_DEFINITION,
    CREATE_TAG_DEFINITION,
    DELETE_ACCOUNT_CONTACT_DEFINITION,
    DELETE_ACCOUNT_DEFINITION,
    DELETE_CONNECTION_DEFINITION,
    DELETE_DEAL_DEFINITION,
    DELETE_ECOMMERCE_CUSTOMER_DEFINITION,
    DELETE_TAG_DEFINITION,
    GET_ACCOUNT_CONTACT_DEFINITION,
    GET_ACCOUNT_DEFINITION,
    GET_CONNECTION_DEFINITION,
    GET_CONTACT_DEFINITION,
    GET_DEAL_DEFINITION,
    GET_DEAL_NOTE_DEFINITION,
    GET_ECOMMERCE_CUSTOMER_DEFINITION,
    GET_ECOMMERCE_ORDER_DEFINITION,
    GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION,
    GET_LIST_DEFINITION,
    GET_TAG_DEFINITION,
    LIST_ACCOUNT_CONTACTS_DEFINITION,
    LIST_ACCOUNTS_DEFINITION,
    LIST_CONNECTIONS_DEFINITION,
    LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION,
    LIST_CONTACT_TAGS_DEFINITION,
    LIST_CONTACTS_DEFINITION,
    LIST_DEAL_NOTES_DEFINITION,
    LIST_DEALS_DEFINITION,
    LIST_ECOMMERCE_CUSTOMERS_DEFINITION,
    LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION,
    LIST_ECOMMERCE_ORDERS_DEFINITION,
    LIST_LISTS_DEFINITION,
    LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION,
    LIST_TAGS_DEFINITION,
    REMOVE_TAG_FROM_CONTACT_DEFINITION,
    SUBSCRIBE_CONTACT_TO_LIST_DEFINITION,
    SYNC_CONTACT_DEFINITION,
    UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION,
    UPDATE_ACCOUNT_CONTACT_DEFINITION,
    UPDATE_ACCOUNT_DEFINITION,
    UPDATE_CONNECTION_DEFINITION,
    UPDATE_CONTACT_DEFINITION,
    UPDATE_DEAL_DEFINITION,
    UPDATE_DEAL_NOTE_DEFINITION,
    UPDATE_ECOMMERCE_CUSTOMER_DEFINITION,
    UPDATE_TAG_DEFINITION,
    UPSERT_ECOMMERCE_ORDER_DEFINITION,
)
from .models import (
    AccountContactAssociation,
    AccountContactDeletion,
    AccountContactsPage,
    AccountDeletion,
    AccountMetadata,
    AccountsPage,
    ApplyTagToContactInput,
    ConnectionDeletion,
    ConnectionMetadata,
    ConnectionsPage,
    ContactListMembership,
    ContactListMembershipsPage,
    ContactMetadata,
    ContactsPage,
    ContactTagAssociation,
    ContactTagAssociations,
    ContactTagRemoval,
    CreateAccountContactInput,
    CreateAccountInput,
    CreateConnectionInput,
    CreateDealInput,
    CreateDealNoteInput,
    CreateEcommerceCustomerInput,
    CreateTagInput,
    DealDeletion,
    DealMetadata,
    DealNoteMetadata,
    DealNotesPage,
    DealsPage,
    DeleteAccountContactInput,
    DeleteAccountInput,
    DeleteConnectionInput,
    DeleteDealInput,
    DeleteEcommerceCustomerInput,
    DeleteTagInput,
    EcommerceCustomerDeletion,
    EcommerceCustomerMetadata,
    EcommerceCustomersPage,
    EcommerceOrderMetadata,
    EcommerceOrderProductMetadata,
    EcommerceOrderProductsPage,
    EcommerceOrdersPage,
    EcommerceOrderUpsertMetadata,
    GetAccountContactInput,
    GetAccountInput,
    GetConnectionInput,
    GetContactInput,
    GetDealInput,
    GetDealNoteInput,
    GetEcommerceCustomerInput,
    GetEcommerceOrderInput,
    GetEcommerceOrderProductInput,
    GetListInput,
    GetTagInput,
    ListAccountContactsInput,
    ListAccountsInput,
    ListConnectionsInput,
    ListContactListMembershipsInput,
    ListContactsInput,
    ListContactTagsInput,
    ListDealNotesInput,
    ListDealsInput,
    ListEcommerceCustomersInput,
    ListEcommerceOrderProductsInput,
    ListEcommerceOrdersInput,
    ListListsInput,
    ListMetadata,
    ListProductsForEcommerceOrderInput,
    ListsPage,
    ListTagsInput,
    RemoveTagFromContactInput,
    SetContactListMembershipInput,
    SyncContactInput,
    TagDeletion,
    TagMetadata,
    TagsPage,
    UpdateAccountContactInput,
    UpdateAccountInput,
    UpdateConnectionInput,
    UpdateContactInput,
    UpdateDealInput,
    UpdateDealNoteInput,
    UpdateEcommerceCustomerInput,
    UpdateTagInput,
    UpsertEcommerceOrderInput,
)

_NUMERIC_ID = re.compile(r"[0-9]{1,24}\Z")
_COUNT = re.compile(r"\+?[0-9]+\Z")
WrittenResource = TypeVar(
    "WrittenResource",
    bound=AccountMetadata
    | AccountContactAssociation
    | ConnectionMetadata
    | ContactMetadata
    | DealMetadata
    | DealNoteMetadata
    | EcommerceCustomerMetadata
    | TagMetadata,
)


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


_JSON_STRING_TOKEN = r'"(?:[^"\\]|\\.)*"'
_JSON_STRING_PAIR = re.compile(rf"(?P<key>{_JSON_STRING_TOKEN})(?:\s*:\s*(?P<value>{_JSON_STRING_TOKEN}))?")


def _decode_document(body: bytes, integer_fields: frozenset[str]) -> Any:
    document = body.decode("utf-8", errors="replace")
    if integer_fields and "\\" in document:

        def preserve_integer_spelling(match: re.Match[str]) -> str:
            value = match["value"]
            if value and "\\" in value and json.loads(match["key"]).lower() in integer_fields:
                # Go parses these fields as raw tokens, so escaped digits are invalid.
                start = match.start("value") - match.start() + 1
                return match[0][:start] + "!" + match[0][start:]
            return match[0]

        document = _JSON_STRING_PAIR.sub(preserve_integer_spelling, document)
    return json.loads(document, parse_constant=_reject_non_json_number)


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

    def list_deals(self) -> "ListDealsOperation":
        """Bind the listDeals Query."""
        return ListDealsOperation(self)

    def get_deal(self) -> "GetDealOperation":
        """Bind the getDeal Query."""
        return GetDealOperation(self)

    def list_ecommerce_customers(self) -> "ListEcommerceCustomersOperation":
        """Bind the listEcommerceCustomers Query."""
        return ListEcommerceCustomersOperation(self)

    def get_ecommerce_customer(self) -> "GetEcommerceCustomerOperation":
        """Bind the getEcommerceCustomer Query."""
        return GetEcommerceCustomerOperation(self)

    def list_ecommerce_orders(self) -> "ListEcommerceOrdersOperation":
        """Bind the listEcommerceOrders Query."""
        return ListEcommerceOrdersOperation(self)

    def get_ecommerce_order(self) -> "GetEcommerceOrderOperation":
        """Bind the getEcommerceOrder Query."""
        return GetEcommerceOrderOperation(self)

    def list_ecommerce_order_products(self) -> "ListEcommerceOrderProductsOperation":
        """Bind the listEcommerceOrderProducts Query."""
        return ListEcommerceOrderProductsOperation(self)

    def get_ecommerce_order_product(self) -> "GetEcommerceOrderProductOperation":
        """Bind the getEcommerceOrderProduct Query."""
        return GetEcommerceOrderProductOperation(self)

    def list_products_for_ecommerce_order(self) -> "ListProductsForEcommerceOrderOperation":
        """Bind the listProductsForEcommerceOrder Query."""
        return ListProductsForEcommerceOrderOperation(self)

    def delete_account(self) -> "DeleteAccountOperation":
        """Bind the deleteAccount Mutation."""
        return DeleteAccountOperation(self)

    def delete_account_contact(self) -> "DeleteAccountContactOperation":
        """Bind the deleteAccountContact Mutation."""
        return DeleteAccountContactOperation(self)

    def delete_connection(self) -> "DeleteConnectionOperation":
        """Bind the deleteConnection Mutation."""
        return DeleteConnectionOperation(self)

    def delete_deal(self) -> "DeleteDealOperation":
        """Bind the deleteDeal Mutation."""
        return DeleteDealOperation(self)

    def delete_ecommerce_customer(self) -> "DeleteEcommerceCustomerOperation":
        """Bind the deleteEcommerceCustomer Mutation."""
        return DeleteEcommerceCustomerOperation(self)

    def delete_tag(self) -> "DeleteTagOperation":
        """Bind the deleteTag Mutation."""
        return DeleteTagOperation(self)

    def update_account(self) -> "UpdateAccountOperation":
        """Bind the updateAccount Mutation."""
        return UpdateAccountOperation(self)

    def update_account_contact(self) -> "UpdateAccountContactOperation":
        """Bind the updateAccountContact Mutation."""
        return UpdateAccountContactOperation(self)

    def update_connection(self) -> "UpdateConnectionOperation":
        """Bind the updateConnection Mutation."""
        return UpdateConnectionOperation(self)

    def update_contact(self) -> "UpdateContactOperation":
        """Bind the updateContact Mutation."""
        return UpdateContactOperation(self)

    def sync_contact(self) -> "SyncContactOperation":
        """Bind the syncContact Mutation."""
        return SyncContactOperation(self)

    def update_deal(self) -> "UpdateDealOperation":
        """Bind the updateDeal Mutation."""
        return UpdateDealOperation(self)

    def update_deal_note(self) -> "UpdateDealNoteOperation":
        """Bind the updateDealNote Mutation."""
        return UpdateDealNoteOperation(self)

    def update_ecommerce_customer(self) -> "UpdateEcommerceCustomerOperation":
        """Bind the updateEcommerceCustomer Mutation."""
        return UpdateEcommerceCustomerOperation(self)

    def update_tag(self) -> "UpdateTagOperation":
        """Bind the updateTag Mutation."""
        return UpdateTagOperation(self)

    def create_account(self) -> "CreateAccountOperation":
        """Bind the createAccount Mutation."""
        return CreateAccountOperation(self)

    def create_account_contact(self) -> "CreateAccountContactOperation":
        """Bind the createAccountContact Mutation."""
        return CreateAccountContactOperation(self)

    def create_connection(self) -> "CreateConnectionOperation":
        """Bind the createConnection Mutation."""
        return CreateConnectionOperation(self)

    def create_deal(self) -> "CreateDealOperation":
        """Bind the createDeal Mutation."""
        return CreateDealOperation(self)

    def create_deal_note(self) -> "CreateDealNoteOperation":
        """Bind the createDealNote Mutation."""
        return CreateDealNoteOperation(self)

    def create_ecommerce_customer(self) -> "CreateEcommerceCustomerOperation":
        """Bind the createEcommerceCustomer Mutation."""
        return CreateEcommerceCustomerOperation(self)

    def create_tag(self) -> "CreateTagOperation":
        """Bind the createTag Mutation."""
        return CreateTagOperation(self)

    def upsert_ecommerce_order(self) -> "UpsertEcommerceOrderOperation":
        """Bind the upsertEcommerceOrder Mutation."""
        return UpsertEcommerceOrderOperation(self)

    def apply_tag_to_contact(self) -> "ApplyTagToContactOperation":
        """Bind the applyTagToContact Mutation."""
        return ApplyTagToContactOperation(self)

    def remove_tag_from_contact(self) -> "RemoveTagFromContactOperation":
        """Bind the removeTagFromContact Mutation."""
        return RemoveTagFromContactOperation(self)

    def subscribe_contact_to_list(self) -> "SubscribeContactToListOperation":
        """Bind the subscribeContactToList Mutation."""
        return SubscribeContactToListOperation(self)

    def unsubscribe_contact_from_list(self) -> "UnsubscribeContactFromListOperation":
        """Bind the unsubscribeContactFromList Mutation."""
        return UnsubscribeContactFromListOperation(self)

    async def aclose(self) -> None:
        """Close the provider transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _request(
        self,
        call: Call,
        operation: str,
        method: str,
        path: str,
        payload: dict[str, object] | None = None,
    ) -> httpx.Response | _Outcome:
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
                method,
                self.base_url + path,
                headers={"Accept": "application/json", "Api-Token": token},
                json=payload,
            )
        except (httpx.HTTPError, ValueError):
            return _Outcome(
                "",
                Failure(FailureKind.TRANSPORT, "activecampaign", operation, "ActiveCampaign request failed"),
                True,
            )
        try:
            response, _ = await send_traced(self.http_client, request)
            return response
        except ProviderTransportError:
            return _Outcome(
                "",
                Failure(FailureKind.TRANSPORT, "activecampaign", operation, "ActiveCampaign request failed"),
                True,
            )

    async def _contact_request(
        self, call: Call, operation: str, method: str, path: str, payload: dict[str, object] | None = None
    ) -> "_ContactResponse":
        response = await self._request(call, operation, method, path, payload)
        if isinstance(response, _Outcome):
            return _ContactResponse(error=response.failure.kind)
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("retry-after", ""), datetime.now(UTC))
            try:
                return _ContactResponse(
                    status, delay, await read_bounded_body(response, self.max_response_bytes)
                )
            except BodyTooLargeError:
                return _ContactResponse(status, delay, error=FailureKind.RESPONSE_TOO_LARGE)
            except ProviderTransportError:
                return _ContactResponse(status, delay, error=FailureKind.TRANSPORT)
        finally:
            await response.aclose()

    async def _write_resource(
        self,
        call: Call,
        operation: str,
        method: str,
        path: str,
        field: str,
        replacements: dict[str, object],
        project: Callable[[dict[str, Any]], WrittenResource],
        empty: WrittenResource,
        expected_id: str = "",
    ) -> MutationAttempt[WrittenResource]:
        transport = Failure(
            FailureKind.TRANSPORT, "activecampaign", operation, "ActiveCampaign request failed"
        )
        response = await self._request(call, operation, method, path, {field: replacements})
        if isinstance(response, _Outcome):
            return MutationAttempt.retry(transport)
        try:
            status = response.status_code
            if status in (429, 503):
                delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                return MutationAttempt.retry(
                    Failure(kind, "activecampaign", operation, f"ActiveCampaign returned HTTP {status}"),
                    delay,
                )
            accepted = status == 200 or (
                status == 201 and operation in ("syncContact", "updateContact", "updateTag")
            )
            if 200 <= status < 300 and not accepted:
                return _mutation_rejected(operation, status, empty)
            if not accepted and call.context is not None and call.context.attempt > 1:
                return MutationAttempt.retry(transport)
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                if not accepted or operation == "updateAccount":
                    return MutationAttempt.retry(transport)
                return MutationAttempt.retry(
                    Failure(
                        FailureKind.RESPONSE_TOO_LARGE,
                        "activecampaign",
                        operation,
                        "ActiveCampaign response exceeded the configured limit",
                    )
                )
            except ProviderTransportError:
                return MutationAttempt.retry(transport)
            if not accepted:
                if not _is_definite_refusal(status, body):
                    return MutationAttempt.retry(transport)
                if status == 404 and operation != "syncContact":
                    return MutationAttempt.branch_result(
                        "notFound",
                        empty,
                        Receipt(),
                        Failure(
                            FailureKind.NOT_FOUND,
                            "activecampaign",
                            operation,
                            "ActiveCampaign did not find the resource",
                        ),
                    )
                return _mutation_rejected(operation, status, empty)
            try:
                document = _decode_document(
                    body, _DEAL_INTEGERS if operation == "updateDeal" else frozenset()
                )
                value = project(_record(_record(document).get(field.lower())))
                if expected_id and value.id != expected_id:
                    raise ValueError("unexpected resource ID")
            except (ValueError, RecursionError):
                return MutationAttempt.retry(
                    Failure(
                        FailureKind.PROTOCOL,
                        "activecampaign",
                        operation,
                        "ActiveCampaign returned invalid JSON",
                    )
                )
            receipt = Receipt(
                call_id=call.id,
                idempotency_key=call.idempotency_key,
                provider="activecampaign",
                provider_object_id=value.id,
                observed_at=datetime.now(UTC),
            )
            return MutationAttempt.branch_result(
                "synced" if operation == "syncContact" else "updated", value, receipt
            )
        finally:
            await response.aclose()

    async def _delete_resource(
        self,
        call: Call,
        operation: str,
        collection: str,
        resource_id: str,
        label: str,
        deleted: Output,
        empty: Output,
    ) -> MutationAttempt[Output]:
        if not _is_numeric_id(resource_id):
            return MutationAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                Failure(FailureKind.VALIDATION, "activecampaign", operation, f"{label} ID must be numeric"),
            )
        transport = Failure(
            FailureKind.TRANSPORT, "activecampaign", operation, "ActiveCampaign request failed"
        )
        response = await self._request(call, operation, "DELETE", f"/{collection}/{resource_id}")
        if isinstance(response, _Outcome):
            return MutationAttempt.retry(transport)
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status in (429, 503):
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                return MutationAttempt.retry(
                    Failure(kind, "activecampaign", operation, f"ActiveCampaign returned HTTP {status}"),
                    retry_after,
                )
            is_success_status = status == 200 or (status == 204 and operation != "deleteTag")
            if 200 <= status < 300 and not is_success_status:
                return _mutation_rejected(operation, status, empty)
            if not is_success_status and call.context is not None and call.context.attempt > 1:
                return MutationAttempt.retry(transport)
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                if not is_success_status:
                    return MutationAttempt.retry(transport)
                return MutationAttempt.retry(
                    Failure(
                        FailureKind.RESPONSE_TOO_LARGE,
                        "activecampaign",
                        operation,
                        "ActiveCampaign response exceeded the configured limit",
                    )
                )
            except ProviderTransportError:
                return MutationAttempt.retry(transport)
            if not is_success_status:
                if not _is_definite_refusal(status, body):
                    return MutationAttempt.retry(transport)
                if status != 404:
                    return _mutation_rejected(operation, status, empty)
            if status == 200 and (body or operation in ("deleteTag", "deleteDeal")):
                try:
                    _decode_document(body, frozenset())
                except (ValueError, RecursionError):
                    return MutationAttempt.retry(
                        Failure(
                            FailureKind.PROTOCOL,
                            "activecampaign",
                            operation,
                            "ActiveCampaign returned invalid JSON",
                        )
                    )
            receipt = Receipt(
                call_id=call.id,
                idempotency_key=call.idempotency_key,
                provider="activecampaign",
                provider_object_id=resource_id,
                observed_at=datetime.now(UTC),
            )
            return MutationAttempt.branch_result("deleted", deleted, receipt)
        finally:
            await response.aclose()

    async def get(
        self,
        call: Call,
        operation: str,
        path: str,
        has_not_found: bool,
        integer_fields: frozenset[str] = frozenset(),
    ) -> Any:
        """Fetch JSON or return a classified failure without exposing provider data."""
        response = await self._request(call, operation, "GET", path)
        if isinstance(response, _Outcome):
            return response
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
                return _decode_document(body, integer_fields)
            except (ValueError, UnicodeDecodeError):
                return _failure(
                    operation, "invalidResponse", FailureKind.PROTOCOL, "ActiveCampaign returned invalid JSON"
                )
        finally:
            await response.aclose()


def _mutation_rejected(operation: str, status: int, empty: Output) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        "providerRejected",
        empty,
        Receipt(),
        Failure(
            FailureKind.PROVIDER_REJECTION,
            "activecampaign",
            operation,
            f"ActiveCampaign rejected HTTP {status}",
        ),
    )


def _is_definite_refusal(status: int, body: bytes) -> bool:
    if status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        document = _decode_document(body, frozenset())
    except (ValueError, RecursionError):
        return False
    if (
        not isinstance(document, dict)
        or not isinstance(document.get("errors"), list)
        or not document["errors"]
    ):
        return False
    return not any(
        key in document
        for key in (
            "account",
            "accountContact",
            "connection",
            "contact",
            "deal",
            "ecomCustomer",
            "note",
            "contactList",
            "tag",
        )
    )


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
    *,
    integer_fields: frozenset[str] = frozenset(),
) -> QueryAttempt[Output]:
    if not _is_numeric_id(identifier):
        return _failure(operation, "defect", FailureKind.VALIDATION, "invalid resource ID").with_empty(empty)
    reply = await client.get(call, operation, f"/{path}/{identifier}", True, integer_fields)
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
    integer_fields: frozenset[str] = frozenset(),
    order_id: str | None = None,
    page_total: Callable[[dict[str, Any], int], int] | None = None,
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
    resource = f"/{collection}" if order_id is None else f"/ecomOrders/{order_id}/orderProducts"
    path = resource + (f"?{query}" if query else "")
    reply = await client.get(call, operation, path, order_id is not None, integer_fields)
    if isinstance(reply, _Outcome):
        return reply.with_empty(empty)
    try:
        envelope = _record(reply)
        rows = envelope.get(collection.lower())
        if not isinstance(rows, list):
            raise ValueError("missing collection")
        total = (
            page_total(envelope, len(rows))
            if page_total
            else _count(_text(_record(envelope.get("meta")), "total"))
        )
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
            integer_fields=frozenset({"status"}),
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


def _provider_integer(value: object, minimum: int = -(1 << 63), maximum: int = (1 << 63) - 1) -> int:
    if type(value) is int:
        number = value
    elif isinstance(value, str) and re.fullmatch(r"[+-]?[0-9]+", value):
        digits = value.lstrip("+-").lstrip("0") or "0"
        if len(digits) > 19:
            raise ValueError("integer out of range")
        number = -int(digits) if value.startswith("-") else int(digits)
    else:
        raise ValueError("expected an integer")
    if not minimum <= number <= maximum:
        raise ValueError("integer out of range")
    return number


def _deal_total(envelope: dict[str, Any], size: int) -> int:
    return _provider_integer(_record(envelope.get("meta")).get("total"), 0)


def _product_total(envelope: dict[str, Any], size: int) -> int:
    if envelope.get("meta") is None:
        return size
    return _count(_text(_record(envelope["meta"]), "total"))


def _deal(row: dict[str, Any]) -> DealMetadata:
    return DealMetadata(
        id=_identifier(row),
        title=_required(row, "title"),
        contact_id=_text(row, "contact"),
        stage_id=_text(row, "stage"),
        currency=_text(row, "currency").upper(),
        value_minor=_provider_integer(row.get("value", 0)),
        status=_provider_integer(row.get("status", 0), 0, 2),
    )


_EMAIL_SPECIALS = frozenset('()<>[]:;@\\,"')


def _email_atom(part: str) -> bool:
    return (
        bool(part)
        and not part.startswith(".")
        and not part.endswith(".")
        and ".." not in part
        and all(ord(ch) >= 33 and ord(ch) != 127 and ch not in _EMAIL_SPECIALS for ch in part)
    )


def _valid_customer_email(email: str) -> bool:
    if not isinstance(email, str) or email.strip() != email or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    if not _email_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        literal = domain[1:-1]
        if "%" in literal:
            return False
        try:
            ip_address(literal)
        except ValueError:
            return False
        return True
    return _email_atom(domain)


def _customer_email(row: dict[str, Any]) -> str:
    email = _text(row, "email")
    if not _valid_customer_email(email):
        raise ValueError("invalid customer email")
    return email


def _commerce_filters(connection_id: str, external_id: str, email: str) -> dict[str, str] | None:
    if (
        (connection_id and not _is_numeric_id(connection_id))
        or not _valid_connection_filter(external_id)
        or (email and not _valid_customer_email(email))
    ):
        return None
    return {
        key: value
        for key, value in (
            ("filters[connectionid]", connection_id),
            ("filters[externalid]", external_id),
            ("filters[email]", email),
        )
        if value
    }


def _customer(row: dict[str, Any]) -> EcommerceCustomerMetadata:
    return EcommerceCustomerMetadata(
        id=_identifier(row),
        connection_id=_identifier(row, "connectionid"),
        external_id=_required(row, "externalid"),
        email=_customer_email(row),
    )


def _order(row: dict[str, Any]) -> EcommerceOrderMetadata:
    currency = _text(row, "currency")
    if len(currency.encode("utf-8")) != 3:
        raise ValueError("invalid order currency")
    return EcommerceOrderMetadata(
        id=_identifier(row),
        connection_id=_identifier(row, "connectionid"),
        external_id=_required(row, "externalid"),
        customer_id=_identifier(row, "customerid"),
        email=_customer_email(row),
        currency=currency,
        total_minor=_provider_integer(row.get("totalprice")),
        state=_provider_integer(row.get("state"), 0, 9),
    )


def _product(row: dict[str, Any]) -> EcommerceOrderProductMetadata:
    return EcommerceOrderProductMetadata(
        id=_identifier(row),
        order_id=_identifier(row, "orderid"),
        external_id=_required(row, "externalid"),
        name=_required(row, "name"),
        price_minor=_provider_integer(row.get("price")),
        quantity=_provider_integer(row.get("quantity"), 0),
    )


_DEAL_INTEGERS = frozenset({"value", "status", "total"})
_ORDER_INTEGERS = frozenset({"totalprice", "state"})
_PRODUCT_INTEGERS = frozenset({"price", "quantity"})


class ListDealsOperation:
    """Read listDeals metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_DEALS_DEFINITION

    async def invoke(self, call: Call, input: ListDealsInput) -> QueryAttempt[DealsPage]:
        """Validate the selection and project the provider response."""
        return await _list_metadata(
            self.client,
            call,
            "listDeals",
            "deals",
            input,
            _deal,
            DealsPage,
            DealsPage(),
            page_total=_deal_total,
            integer_fields=_DEAL_INTEGERS,
        )


class GetDealOperation:
    """Read getDeal metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_DEAL_DEFINITION

    async def invoke(self, call: Call, input: GetDealInput) -> QueryAttempt[DealMetadata]:
        """Validate the selection and project the provider response."""
        return await _get_metadata(
            self.client,
            call,
            "getDeal",
            "deals",
            input.deal_id,
            "deal",
            _deal,
            DealMetadata(),
            integer_fields=_DEAL_INTEGERS,
        )


class ListEcommerceCustomersOperation:
    """Read listEcommerceCustomers metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_ECOMMERCE_CUSTOMERS_DEFINITION

    async def invoke(
        self, call: Call, input: ListEcommerceCustomersInput
    ) -> QueryAttempt[EcommerceCustomersPage]:
        """Validate the selection and project the provider response."""
        filters = _commerce_filters(input.connection_id, input.external_id, input.email)
        if filters is None:
            return _failure(
                "listEcommerceCustomers",
                "defect",
                FailureKind.VALIDATION,
                "invalid connection, external ID or buyer email",
            ).with_empty(EcommerceCustomersPage())
        return await _list_metadata(
            self.client,
            call,
            "listEcommerceCustomers",
            "ecomCustomers",
            input,
            _customer,
            lambda rows, offset, limit, total: EcommerceCustomersPage(rows, total),
            EcommerceCustomersPage(),
            provider_pagination=True,
            filters=filters,
        )


class GetEcommerceCustomerOperation:
    """Read getEcommerceCustomer metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_ECOMMERCE_CUSTOMER_DEFINITION

    async def invoke(
        self, call: Call, input: GetEcommerceCustomerInput
    ) -> QueryAttempt[EcommerceCustomerMetadata]:
        """Validate the selection and project the provider response."""
        return await _get_metadata(
            self.client,
            call,
            "getEcommerceCustomer",
            "ecomCustomers",
            input.customer_id,
            "ecomCustomer",
            _customer,
            EcommerceCustomerMetadata(),
        )


class ListEcommerceOrdersOperation:
    """Read listEcommerceOrders metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_ECOMMERCE_ORDERS_DEFINITION

    async def invoke(self, call: Call, input: ListEcommerceOrdersInput) -> QueryAttempt[EcommerceOrdersPage]:
        """Validate the selection and project the provider response."""
        filters = _commerce_filters(input.connection_id, input.external_id, input.email)
        if filters is None:
            return _failure(
                "listEcommerceOrders",
                "defect",
                FailureKind.VALIDATION,
                "invalid connection, external ID or buyer email",
            ).with_empty(EcommerceOrdersPage())
        return await _list_metadata(
            self.client,
            call,
            "listEcommerceOrders",
            "ecomOrders",
            input,
            _order,
            lambda rows, offset, limit, total: EcommerceOrdersPage(rows, total),
            EcommerceOrdersPage(),
            provider_pagination=True,
            filters=filters,
            integer_fields=_ORDER_INTEGERS,
        )


class GetEcommerceOrderOperation:
    """Read getEcommerceOrder metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_ECOMMERCE_ORDER_DEFINITION

    async def invoke(self, call: Call, input: GetEcommerceOrderInput) -> QueryAttempt[EcommerceOrderMetadata]:
        """Validate the selection and project the provider response."""
        return await _get_metadata(
            self.client,
            call,
            "getEcommerceOrder",
            "ecomOrders",
            input.order_id,
            "ecomOrder",
            _order,
            EcommerceOrderMetadata(),
            integer_fields=_ORDER_INTEGERS,
        )


class ListEcommerceOrderProductsOperation:
    """Read listEcommerceOrderProducts metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION

    async def invoke(
        self, call: Call, input: ListEcommerceOrderProductsInput
    ) -> QueryAttempt[EcommerceOrderProductsPage]:
        """Validate the selection and project the provider response."""
        return await _list_metadata(
            self.client,
            call,
            "listEcommerceOrderProducts",
            "ecomOrderProducts",
            input,
            _product,
            lambda rows, offset, limit, total: EcommerceOrderProductsPage(rows, total),
            EcommerceOrderProductsPage(),
            provider_pagination=True,
            page_total=_product_total,
            integer_fields=_PRODUCT_INTEGERS,
        )


class GetEcommerceOrderProductOperation:
    """Read getEcommerceOrderProduct metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION

    async def invoke(
        self, call: Call, input: GetEcommerceOrderProductInput
    ) -> QueryAttempt[EcommerceOrderProductMetadata]:
        """Validate the selection and project the provider response."""
        return await _get_metadata(
            self.client,
            call,
            "getEcommerceOrderProduct",
            "ecomOrderProducts",
            input.product_id,
            "ecomOrderProduct",
            _product,
            EcommerceOrderProductMetadata(),
            integer_fields=_PRODUCT_INTEGERS,
        )


class ListProductsForEcommerceOrderOperation:
    """Read listProductsForEcommerceOrder metadata through the bound ActiveCampaign connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION

    async def invoke(
        self, call: Call, input: ListProductsForEcommerceOrderInput
    ) -> QueryAttempt[EcommerceOrderProductsPage]:
        """Validate the selection and project the provider response."""
        if not _is_numeric_id(input.order_id):
            return _failure(
                "listProductsForEcommerceOrder", "defect", FailureKind.VALIDATION, "invalid order ID"
            ).with_empty(EcommerceOrderProductsPage())
        return await _list_metadata(
            self.client,
            call,
            "listProductsForEcommerceOrder",
            "ecomOrderProducts",
            input,
            _product,
            lambda rows, offset, limit, total: EcommerceOrderProductsPage(rows, total),
            EcommerceOrderProductsPage(),
            provider_pagination=True,
            page_total=_product_total,
            order_id=input.order_id,
            integer_fields=_PRODUCT_INTEGERS,
        )


class DeleteAccountOperation:
    """Delete one account by numeric provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deleteAccount contract."""
        return DELETE_ACCOUNT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteAccountInput) -> IdempotencyKey:
        """Correlate retries of the same deletion with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteAccountInput) -> MutationAttempt[AccountDeletion]:
        """Delete the selected account or confirm its absence."""
        return await self.client._delete_resource(
            call,
            "deleteAccount",
            "accounts",
            input.account_id,
            "account",
            AccountDeletion(account_id=input.account_id, deleted=True),
            AccountDeletion(),
        )


class DeleteAccountContactOperation:
    """Delete one link by numeric provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deleteAccountContact contract."""
        return DELETE_ACCOUNT_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteAccountContactInput) -> IdempotencyKey:
        """Correlate retries of the same deletion with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: DeleteAccountContactInput
    ) -> MutationAttempt[AccountContactDeletion]:
        """Delete the selected link or confirm its absence."""
        return await self.client._delete_resource(
            call,
            "deleteAccountContact",
            "accountContacts",
            input.association_id,
            "link",
            AccountContactDeletion(association_id=input.association_id, deleted=True),
            AccountContactDeletion(),
        )


class DeleteConnectionOperation:
    """Delete one connection by numeric provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deleteConnection contract."""
        return DELETE_CONNECTION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteConnectionInput) -> IdempotencyKey:
        """Correlate retries of the same deletion with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteConnectionInput) -> MutationAttempt[ConnectionDeletion]:
        """Delete the selected connection or confirm its absence."""
        return await self.client._delete_resource(
            call,
            "deleteConnection",
            "connections",
            input.connection_id,
            "connection",
            ConnectionDeletion(connection_id=input.connection_id, deleted=True),
            ConnectionDeletion(),
        )


class DeleteDealOperation:
    """Delete one deal by numeric provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deleteDeal contract."""
        return DELETE_DEAL_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteDealInput) -> IdempotencyKey:
        """Correlate retries of the same deletion with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteDealInput) -> MutationAttempt[DealDeletion]:
        """Delete the selected deal or confirm its absence."""
        return await self.client._delete_resource(
            call,
            "deleteDeal",
            "deals",
            input.deal_id,
            "deal",
            DealDeletion(deal_id=input.deal_id, deleted=True),
            DealDeletion(),
        )


class DeleteEcommerceCustomerOperation:
    """Delete one customer by numeric provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deleteEcommerceCustomer contract."""
        return DELETE_ECOMMERCE_CUSTOMER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteEcommerceCustomerInput) -> IdempotencyKey:
        """Correlate retries of the same deletion with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: DeleteEcommerceCustomerInput
    ) -> MutationAttempt[EcommerceCustomerDeletion]:
        """Delete the selected customer or confirm its absence."""
        return await self.client._delete_resource(
            call,
            "deleteEcommerceCustomer",
            "ecomCustomers",
            input.customer_id,
            "customer",
            EcommerceCustomerDeletion(customer_id=input.customer_id, deleted=True),
            EcommerceCustomerDeletion(),
        )


class DeleteTagOperation:
    """Delete one tag by numeric provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deleteTag contract."""
        return DELETE_TAG_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteTagInput) -> IdempotencyKey:
        """Correlate retries of the same deletion with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteTagInput) -> MutationAttempt[TagDeletion]:
        """Delete the selected tag or confirm its absence."""
        return await self.client._delete_resource(
            call,
            "deleteTag",
            "tags",
            input.tag_id,
            "tag",
            TagDeletion(tag_id=input.tag_id, deleted=True),
            TagDeletion(),
        )


def _write_contact(row: dict[str, Any]) -> ContactMetadata:
    return ContactMetadata(
        _identifier(row), _text(row, "email"), _text(row, "firstName"), _text(row, "lastName")
    )


def _valid_account_url(value: str) -> bool:
    if not value:
        return True
    if re.search(r"[\x00-\x1f\x7f]|%(?![0-9a-fA-F]{2})", value):
        return False
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme == "https"
            and bool(parsed.netloc)
            and parsed.username is None
            and not parsed.query
            and not parsed.fragment
            and not re.search(r"[ <>^|\\{}]", parsed.netloc)
            and bool(re.fullmatch(r"(?:\[[^]]+\]|[^:]+)(?::[0-9]*)?", parsed.netloc))
        )
    except ValueError:
        return False


def _valid_update_label(value: str) -> bool:
    # Python also treats the ASCII information separators as whitespace. Go preserves them.
    has_label = bool(value.strip()) or any(character in value for character in "\x1c\x1d\x1e\x1f")
    return has_label and len(value.encode()) <= 250 and "\r" not in value and "\n" not in value


class UpdateAccountOperation:
    """Replace selected account fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateAccount contract."""
        return UPDATE_ACCOUNT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateAccountInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateAccountInput) -> MutationAttempt[AccountMetadata]:
        """Apply the supplied fields and return the confirmed account."""
        if (
            not _is_numeric_id(input.account_id)
            or (input.name is None and input.account_url is None)
            or (input.name is not None and not (_valid_update_label(input.name)))
            or (input.account_url is not None and not (_valid_account_url(input.account_url)))
        ):
            return MutationAttempt.branch_result(
                "defect",
                AccountMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "activecampaign",
                    "updateAccount",
                    "invalid account replacement fields",
                ),
            )
        replacements: dict[str, object] = {}
        if input.name is not None:
            replacements["name"] = input.name
        if input.account_url is not None:
            replacements["accountUrl"] = input.account_url
        return await self.client._write_resource(
            call,
            "updateAccount",
            "PUT",
            f"/accounts/{input.account_id}",
            "account",
            replacements,
            _account,
            AccountMetadata(),
            input.account_id,
        )


class UpdateAccountContactOperation:
    """Replace selected accountContact fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateAccountContact contract."""
        return UPDATE_ACCOUNT_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateAccountContactInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: UpdateAccountContactInput
    ) -> MutationAttempt[AccountContactAssociation]:
        """Apply the supplied fields and return the confirmed accountContact."""
        if (
            not _is_numeric_id(input.association_id)
            or (input.account_id is None and input.job_title is None)
            or (input.account_id is not None and not (_is_numeric_id(input.account_id)))
            or (
                input.job_title is not None
                and not (
                    len(input.job_title.encode()) <= 250
                    and "\r" not in input.job_title
                    and "\n" not in input.job_title
                )
            )
        ):
            return MutationAttempt.branch_result(
                "defect",
                AccountContactAssociation(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "activecampaign",
                    "updateAccountContact",
                    "invalid accountContact replacement fields",
                ),
            )
        replacements: dict[str, object] = {}
        if input.account_id is not None:
            replacements["account"] = input.account_id
        if input.job_title is not None:
            replacements["jobTitle"] = input.job_title
        return await self.client._write_resource(
            call,
            "updateAccountContact",
            "PUT",
            f"/accountContacts/{input.association_id}",
            "accountContact",
            replacements,
            _account_contact,
            AccountContactAssociation(),
            input.association_id,
        )


class UpdateConnectionOperation:
    """Replace selected connection fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateConnection contract."""
        return UPDATE_CONNECTION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateConnectionInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateConnectionInput) -> MutationAttempt[ConnectionMetadata]:
        """Apply the supplied fields and return the confirmed connection."""
        if (
            not _is_numeric_id(input.connection_id)
            or (
                input.service is None
                and input.external_id is None
                and input.name is None
                and input.list_id is None
            )
            or (input.service is not None and not (_valid_update_label(input.service)))
            or (input.external_id is not None and not (_valid_update_label(input.external_id)))
            or (input.name is not None and not (_valid_update_label(input.name)))
            or (input.list_id is not None and not (_is_numeric_id(input.list_id)))
        ):
            return MutationAttempt.branch_result(
                "defect",
                ConnectionMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "activecampaign",
                    "updateConnection",
                    "invalid connection replacement fields",
                ),
            )
        replacements: dict[str, object] = {}
        if input.service is not None:
            replacements["service"] = input.service
        if input.external_id is not None:
            replacements["externalid"] = input.external_id
        if input.name is not None:
            replacements["name"] = input.name
        if input.list_id is not None:
            replacements["listId"] = input.list_id
        return await self.client._write_resource(
            call,
            "updateConnection",
            "PUT",
            f"/connections/{input.connection_id}",
            "connection",
            replacements,
            _commerce_connection,
            ConnectionMetadata(),
            input.connection_id,
        )


class UpdateContactOperation:
    """Replace selected contact fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateContact contract."""
        return UPDATE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateContactInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateContactInput) -> MutationAttempt[ContactMetadata]:
        """Apply the supplied fields and return the confirmed contact."""
        if (
            not _is_numeric_id(input.contact_id)
            or (input.email is None and input.first_name is None and input.last_name is None)
            or (input.email is not None and not (_valid_customer_email(input.email)))
        ):
            return MutationAttempt.branch_result(
                "defect",
                ContactMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "activecampaign",
                    "updateContact",
                    "invalid contact replacement fields",
                ),
            )
        replacements: dict[str, object] = {}
        if input.email is not None:
            replacements["email"] = input.email
        if input.first_name is not None:
            replacements["firstName"] = input.first_name
        if input.last_name is not None:
            replacements["lastName"] = input.last_name
        return await self.client._write_resource(
            call,
            "updateContact",
            "PUT",
            f"/contacts/{input.contact_id}",
            "contact",
            replacements,
            _write_contact,
            ContactMetadata(),
        )


class SyncContactOperation:
    """Upsert a contact by email."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated syncContact contract."""
        return SYNC_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SyncContactInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: SyncContactInput) -> MutationAttempt[ContactMetadata]:
        """Apply the supplied fields and return the confirmed contact."""
        if not (_valid_customer_email(input.email)):
            return MutationAttempt.branch_result(
                "defect",
                ContactMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "activecampaign",
                    "syncContact",
                    "invalid contact replacement fields",
                ),
            )
        replacements: dict[str, object] = {}
        replacements["email"] = input.email
        if input.first_name is not None:
            replacements["firstName"] = input.first_name
        if input.last_name is not None:
            replacements["lastName"] = input.last_name
        return await self.client._write_resource(
            call,
            "syncContact",
            "POST",
            "/contact/sync",
            "contact",
            replacements,
            _write_contact,
            ContactMetadata(),
        )


class UpdateDealOperation:
    """Replace selected deal fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateDeal contract."""
        return UPDATE_DEAL_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateDealInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateDealInput) -> MutationAttempt[DealMetadata]:
        """Apply the supplied fields and return the confirmed deal."""
        if (
            not _is_numeric_id(input.deal_id)
            or (
                input.title is None
                and input.stage_id is None
                and input.value_minor is None
                and input.currency is None
                and input.status is None
            )
            or (input.title is not None and not (input.title.strip() and len(input.title.encode()) <= 250))
            or (input.stage_id is not None and not (_is_numeric_id(input.stage_id)))
            or (
                input.value_minor is not None
                and not (type(input.value_minor) is int and 0 <= input.value_minor < 1 << 63)
            )
            or (input.currency is not None and not (re.fullmatch(r"[A-Z]{3}", input.currency)))
            or (input.status is not None and not (type(input.status) is int and 0 <= input.status <= 2))
        ):
            return MutationAttempt.branch_result(
                "defect",
                DealMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION, "activecampaign", "updateDeal", "invalid deal replacement fields"
                ),
            )
        replacements: dict[str, object] = {}
        if input.title is not None:
            replacements["title"] = input.title
        if input.stage_id is not None:
            replacements["stage"] = input.stage_id
        if input.value_minor is not None:
            replacements["value"] = input.value_minor
        if input.currency is not None:
            replacements["currency"] = input.currency.lower()
        if input.status is not None:
            replacements["status"] = input.status
        return await self.client._write_resource(
            call, "updateDeal", "PUT", f"/deals/{input.deal_id}", "deal", replacements, _deal, DealMetadata()
        )


class UpdateDealNoteOperation:
    """Replace selected note fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateDealNote contract."""
        return UPDATE_DEAL_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateDealNoteInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateDealNoteInput) -> MutationAttempt[DealNoteMetadata]:
        """Apply the supplied fields and return the confirmed note."""
        if (
            not _is_numeric_id(input.deal_id)
            or not _is_numeric_id(input.note_id)
            or (not (input.text.strip() and len(input.text.encode()) <= 100000))
        ):
            return MutationAttempt.branch_result(
                "defect",
                DealNoteMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "activecampaign",
                    "updateDealNote",
                    "invalid note replacement fields",
                ),
            )
        replacements: dict[str, object] = {}
        replacements["note"] = input.text
        return await self.client._write_resource(
            call,
            "updateDealNote",
            "PUT",
            f"/deals/{input.deal_id}/notes/{input.note_id}",
            "note",
            replacements,
            lambda row: _deal_note(row, input.deal_id),
            DealNoteMetadata(),
        )


class UpdateEcommerceCustomerOperation:
    """Replace selected ecomCustomer fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateEcommerceCustomer contract."""
        return UPDATE_ECOMMERCE_CUSTOMER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateEcommerceCustomerInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: UpdateEcommerceCustomerInput
    ) -> MutationAttempt[EcommerceCustomerMetadata]:
        """Apply the supplied fields and return the confirmed ecomCustomer."""
        if (
            not _is_numeric_id(input.customer_id)
            or (input.external_id is None and input.email is None)
            or (input.external_id is not None and not (_valid_update_label(input.external_id)))
            or (input.email is not None and not (_valid_customer_email(input.email)))
        ):
            return MutationAttempt.branch_result(
                "defect",
                EcommerceCustomerMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "activecampaign",
                    "updateEcommerceCustomer",
                    "invalid ecomCustomer replacement fields",
                ),
            )
        replacements: dict[str, object] = {}
        if input.external_id is not None:
            replacements["externalid"] = input.external_id
        if input.email is not None:
            replacements["email"] = input.email
        return await self.client._write_resource(
            call,
            "updateEcommerceCustomer",
            "PUT",
            f"/ecomCustomers/{input.customer_id}",
            "ecomCustomer",
            replacements,
            _customer,
            EcommerceCustomerMetadata(),
            input.customer_id,
        )


class UpdateTagOperation:
    """Replace selected tag fields by provider ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated updateTag contract."""
        return UPDATE_TAG_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateTagInput) -> IdempotencyKey:
        """Use the stable Dex Call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateTagInput) -> MutationAttempt[TagMetadata]:
        """Apply the supplied fields and return the confirmed tag."""
        if not _is_numeric_id(input.tag_id) or (
            not (
                0 < len(input.name) <= 250
                and all(
                    ord(ch) <= 0xFFFF and ch not in ",\r\n<>\ufffd" and not 0xD800 <= ord(ch) <= 0xDFFF
                    for ch in input.name
                )
            )
        ):
            return MutationAttempt.branch_result(
                "defect",
                TagMetadata(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION, "activecampaign", "updateTag", "invalid tag replacement fields"
                ),
            )
        replacements: dict[str, object] = {"tagType": "contact"}
        replacements["tag"] = input.name
        replacements["description"] = input.description
        return await self.client._write_resource(
            call, "updateTag", "PUT", f"/tags/{input.tag_id}", "tag", replacements, _tag, TagMetadata()
        )


@dataclass(frozen=True)
class _ContactResponse:
    status: int = 0
    delay: float = 0
    body: bytes = b""
    error: FailureKind | None = None


def _membership_receipt(call: Call, identifier: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="activecampaign",
        provider_object_id=identifier,
        observed_at=datetime.now(UTC),
    )


def _tag_failure(
    call: Call, operation: str, response: _ContactResponse, accepted: tuple[int, ...], empty: Output
) -> MutationAttempt[Output] | None:
    status = response.status

    def reason(kind: FailureKind) -> Failure:
        return Failure(kind, "activecampaign", operation, "ActiveCampaign tag request could not be confirmed")

    if (
        not 200 <= status < 300
        and status not in (429, 503)
        and (
            response.error
            or (call.context and call.context.attempt > 1)
            or not _is_definite_refusal(status, response.body)
        )
    ):
        return MutationAttempt.retry(reason(FailureKind.TRANSPORT))
    if status == 429 or status == 408 or status >= 500:
        kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
        return MutationAttempt.retry(reason(kind), response.delay)
    if status not in accepted:
        if status == 404:
            return MutationAttempt.branch_result("notFound", empty, Receipt(), reason(FailureKind.NOT_FOUND))
        return _mutation_rejected(operation, status, empty)
    if response.error:
        return MutationAttempt.retry(reason(response.error))
    return None


async def _set_membership(
    client: Client,
    call: Call,
    input: SetContactListMembershipInput,
    definition: MutationDefinition,
    operation: str,
    branch: str,
    target: int,
) -> MutationAttempt[ContactListMembership]:
    empty = ContactListMembership()

    def reason(kind: FailureKind) -> Failure:
        return Failure(
            kind, "activecampaign", operation, "ActiveCampaign membership change could not be confirmed"
        )

    if not _is_numeric_id(input.contact_id) or not _is_numeric_id(input.list_id):
        return MutationAttempt.branch_result("defect", empty, Receipt(), reason(FailureKind.VALIDATION))
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return MutationAttempt.branch_result("defect", empty, Receipt(), reason(FailureKind.LOCAL_DEFECT))
    try:
        if call.context is not None and call.context.has_last_heartbeat_value():
            call.context.get_last_heartbeat_value(dict[str, Any])
    except Exception:
        return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
    prior = decision.prior_send_upper_bound
    if prior == 0:
        query = urlencode({"contact": input.contact_id, "limit": 100, "offset": 0})
        read = await client._contact_request(call, operation, "GET", "/contactLists?" + query)
        if not read.status:
            if read.error == FailureKind.AUTHENTICATION:
                return MutationAttempt.branch_result("defect", empty, Receipt(), reason(read.error))
            return MutationAttempt.retry(reason(FailureKind.TRANSPORT))
        if read.status in (408, 429) or read.status >= 500:
            return MutationAttempt.retry(
                reason(FailureKind.RATE_LIMIT if read.status == 429 else FailureKind.AVAILABILITY), read.delay
            )
        if read.status != 200:
            return _mutation_rejected(operation, read.status, empty)
        if read.error:
            return MutationAttempt.retry(reason(FailureKind.PROTOCOL))
        try:
            envelope = _record(_decode_document(read.body, frozenset({"status"})))
            rows = envelope.get("contactlists")
            if not isinstance(rows, list) or _count(_text(_record(envelope.get("meta")), "total")) > len(
                rows
            ):
                raise ValueError("incomplete membership page")
            memberships = [_contact_membership(_record(row), input.contact_id) for row in rows]
            matches = [row for row in memberships if row.list_id == input.list_id]
            if len(matches) > 1:
                raise ValueError("duplicate list membership")
        except (ValueError, RecursionError):
            return MutationAttempt.retry(reason(FailureKind.PROTOCOL))
        if matches and matches[0].status == target:
            return MutationAttempt.branch_result(branch, matches[0], _membership_receipt(call, matches[0].id))
        if not matches and target == 2:
            return MutationAttempt.branch_result(
                branch,
                ContactListMembership("", input.contact_id, input.list_id, target),
                _membership_receipt(call, ""),
            )
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(empty, reason(FailureKind.TRANSPORT), _membership_receipt(call, ""))
    payload: dict[str, object] = {
        "contactList": {"contact": input.contact_id, "list": input.list_id, "status": target}
    }
    dispatch = _MembershipDispatch(client, call, operation, payload)
    try:
        response = await fence.dispatch(dispatch.send)
    except (InsufficientAttemptTimeError, CheckpointError):
        return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
    except WriteWindowTimeoutError as error:
        response = _ContactResponse(status=error.observed_status or 0, error=FailureKind.TRANSPORT)
    status = response.status
    provider_id = ""
    if (
        status in (429, 503)
        or (not prior and not status and response.error == FailureKind.AUTHENTICATION)
        or (
            not prior
            and not response.error
            and status not in (200, 201)
            and _is_definite_refusal(status, response.body)
        )
    ):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
        if not status:
            return MutationAttempt.branch_result(
                "defect", empty, Receipt(), reason(FailureKind.AUTHENTICATION)
            )
        if status in (429, 503):
            return MutationAttempt.retry(
                reason(FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY), response.delay
            )
        return _mutation_rejected(operation, status, empty)
    if not status:
        unknown = response.error or FailureKind.TRANSPORT
        if unknown == FailureKind.AUTHENTICATION and decision.marker:
            provider_id = decision.marker.provider_id
    elif status in (200, 201):
        try:
            if response.error:
                raise ValueError("membership response incomplete")
            envelope = _record(_decode_document(response.body, frozenset({"status"})))
            value = _contact_membership(_record(envelope.get("contactlist")), input.contact_id)
            if value.list_id != input.list_id or value.status != target:
                raise ValueError("membership does not match change")
        except (ValueError, RecursionError):
            unknown = FailureKind.PROTOCOL
        else:
            try:
                await fence.record_provider_id(value.id)
            except CheckpointError:
                pass  # The provider already confirmed this membership.
            return MutationAttempt.branch_result(branch, value, _membership_receipt(call, value.id))
    else:
        unknown = FailureKind.AVAILABILITY
    if prior + 1 >= call.max_sends:
        return MutationAttempt.uncertain(empty, reason(unknown), _membership_receipt(call, provider_id))
    return MutationAttempt.retry(reason(unknown))


@dataclass(frozen=True)
class _MembershipDispatch:
    client: Client
    call: Call
    operation: str
    payload: dict[str, object]

    async def send(self, deadline: datetime) -> _ContactResponse:
        return await self.client._contact_request(
            self.call, self.operation, "POST", "/contactLists", self.payload
        )


class ApplyTagToContactOperation:
    """Apply an existing tag to a contact."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated applyTagToContact contract."""
        return APPLY_TAG_TO_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ApplyTagToContactInput) -> IdempotencyKey:
        """Correlate attempts using the Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: ApplyTagToContactInput
    ) -> MutationAttempt[ContactTagAssociation]:
        """Apply an existing tag to a contact."""
        operation = "applyTagToContact"
        empty = ContactTagAssociation()
        if not _is_numeric_id(input.contact_id) or not _is_numeric_id(input.tag_id):
            return MutationAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                Failure(
                    FailureKind.VALIDATION, "activecampaign", operation, "contact or tag ID must be numeric"
                ),
            )
        response = await self.client._contact_request(
            call,
            operation,
            "POST",
            f"/contacts/{input.contact_id}/tags",
            {"tagIds": [input.tag_id], "createMissing": False},
        )
        error = _tag_failure(call, operation, response, (201,), empty)
        if error:
            return error
        try:
            rows = _record(_decode_document(response.body, frozenset())).get("contacttags")
            if not isinstance(rows, list) or len(rows) != 1:
                raise ValueError("expected one tag")
            value = _contact_tag(_record(rows[0]), input.contact_id)
            if value.tag_id != input.tag_id:
                raise ValueError("wrong tag")
        except (ValueError, RecursionError):
            return MutationAttempt.retry(
                Failure(FailureKind.PROTOCOL, "activecampaign", operation, "invalid tag association")
            )
        return MutationAttempt.branch_result(
            "applied", value, _membership_receipt(call, value.association_id)
        )


class RemoveTagFromContactOperation:
    """Remove a tag association or confirm its absence."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated removeTagFromContact contract."""
        return REMOVE_TAG_FROM_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: RemoveTagFromContactInput) -> IdempotencyKey:
        """Correlate attempts using the Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: RemoveTagFromContactInput
    ) -> MutationAttempt[ContactTagRemoval]:
        """Remove a tag association or confirm its absence."""
        operation = "removeTagFromContact"
        empty = ContactTagRemoval()
        if not _is_numeric_id(input.contact_id) or not _is_numeric_id(input.tag_id):
            return MutationAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                Failure(
                    FailureKind.VALIDATION, "activecampaign", operation, "contact or tag ID must be numeric"
                ),
            )
        response = await self.client._contact_request(
            call, operation, "DELETE", f"/contacts/{input.contact_id}/tags/{input.tag_id}"
        )
        error = _tag_failure(call, operation, response, (200, 204, 404), empty)
        if error:
            return error
        if response.status == 200 and response.body:
            try:
                _decode_document(response.body, frozenset())
            except (ValueError, RecursionError):
                return MutationAttempt.retry(
                    Failure(FailureKind.PROTOCOL, "activecampaign", operation, "invalid removal response")
                )
        return MutationAttempt.branch_result(
            "removed",
            ContactTagRemoval(input.contact_id, input.tag_id, True),
            _membership_receipt(call, f"{input.contact_id}:{input.tag_id}"),
        )


class SubscribeContactToListOperation:
    """Subscribe a contact after checking its current list membership."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated subscribeContactToList contract."""
        return SUBSCRIBE_CONTACT_TO_LIST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SetContactListMembershipInput) -> IdempotencyKey:
        """Correlate attempts using the Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: SetContactListMembershipInput
    ) -> MutationAttempt[ContactListMembership]:
        """Subscribe a contact after checking its current list membership."""
        return await _set_membership(
            self.client, call, input, self.definition(), "subscribeContactToList", "subscribed", 1
        )


class UnsubscribeContactFromListOperation:
    """Unsubscribe a contact after checking its current list membership."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated unsubscribeContactFromList contract."""
        return UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SetContactListMembershipInput) -> IdempotencyKey:
        """Correlate attempts using the Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: SetContactListMembershipInput
    ) -> MutationAttempt[ContactListMembership]:
        """Unsubscribe a contact after checking its current list membership."""
        return await _set_membership(
            self.client, call, input, self.definition(), "unsubscribeContactFromList", "unsubscribed", 2
        )


@dataclass(frozen=True)
class _CreateDispatch:
    client: Client
    call: Call
    operation: str
    path: str
    payload: dict[str, object]

    async def send(self, deadline: datetime) -> _ContactResponse:
        return await self.client._contact_request(self.call, self.operation, "POST", self.path, self.payload)


async def _create_resource(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    *,
    valid: bool,
    path: str,
    field: str,
    fields: dict[str, object],
    empty: WrittenResource,
    project: Callable[[dict[str, Any]], WrittenResource],
    matches: Callable[[WrittenResource], bool],
    read_path: str | None = None,
) -> MutationAttempt[WrittenResource]:
    operation = definition.operation.operation_id
    is_tag = operation == "createTag"

    def reason(kind: FailureKind) -> Failure:
        return Failure(kind, "activecampaign", operation, "ActiveCampaign create could not be confirmed")

    if not valid:
        return MutationAttempt.branch_result("defect", empty, Receipt(), reason(FailureKind.VALIDATION))
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return MutationAttempt.branch_result("defect", empty, Receipt(), reason(FailureKind.LOCAL_DEFECT))
    try:
        if call.context is not None and call.context.has_last_heartbeat_value():
            call.context.get_last_heartbeat_value(dict[str, Any])
    except Exception:
        return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
    prior = decision.prior_send_upper_bound
    identifier = decision.marker.provider_id if decision.marker else ""
    integers = frozenset({"value", "status"}) if operation == "createDeal" else frozenset()

    def decode(response: _ContactResponse) -> WrittenResource:
        envelope = _record(_decode_document(response.body, integers))
        return project(_record(envelope.get(field.lower())))

    if identifier:
        read = await client._contact_request(call, operation, "GET", (read_path or path) + "/" + identifier)
        if read.status == 200 and not read.error:
            try:
                value = decode(read)
                if matches(value) and (not is_tag or value.id == identifier):
                    return MutationAttempt.branch_result(
                        "created", value, _membership_receipt(call, value.id)
                    )
            except (ValueError, RecursionError):
                pass  # The returned record does not confirm the earlier creation.
        if is_tag:
            if decision.kind != DecisionKind.READ_BACK_REQUIRED:
                return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
        elif read.error or read.status == 429 or read.status >= 500:
            return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
        elif read.status != 404:
            return MutationAttempt.uncertain(
                empty, reason(FailureKind.TRANSPORT), _membership_receipt(call, "")
            )
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(empty, reason(FailureKind.TRANSPORT), _membership_receipt(call, ""))
    dispatch = _CreateDispatch(client, call, operation, path, {field: fields})
    try:
        response = await fence.dispatch(dispatch.send)
    except (InsufficientAttemptTimeError, CheckpointError):
        return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
    except WriteWindowTimeoutError as error:
        response = _ContactResponse(status=error.observed_status or 0, error=FailureKind.TRANSPORT)
    status = response.status
    credential_lost = not status and response.error == FailureKind.AUTHENTICATION
    if (
        status in (429, 503)
        or (not prior and not identifier and credential_lost)
        or (not prior and not response.error and _is_definite_refusal(status, response.body))
    ):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
        if credential_lost:
            return MutationAttempt.branch_result(
                "defect", empty, Receipt(), reason(FailureKind.AUTHENTICATION)
            )
        if status in (429, 503):
            return MutationAttempt.retry(
                reason(FailureKind.RATE_LIMIT if status == 429 or is_tag else FailureKind.AVAILABILITY),
                response.delay,
            )
        return MutationAttempt.branch_result(
            "providerRejected", empty, Receipt(), reason(FailureKind.PROVIDER_REJECTION)
        )
    unknown = FailureKind.TRANSPORT
    if credential_lost:
        unknown = FailureKind.AUTHENTICATION
    elif not is_tag and (status == 408 or status >= 500):
        unknown = FailureKind.AVAILABILITY
    elif status in (200, 201):
        if response.error:
            unknown = FailureKind.PROTOCOL if is_tag else FailureKind.TRANSPORT
        else:
            try:
                value = decode(response)
                if operation == "createTag":
                    confirmed = not (prior and status == 200)
                elif operation == "createDeal":
                    confirmed = True
                elif operation == "createDealNote":
                    confirmed = (
                        read_path is not None
                        and isinstance(value, DealNoteMetadata)
                        and path == f"/deals/{value.deal_id}/notes"
                    )
                else:
                    confirmed = matches(value)
                if not confirmed:
                    raise ValueError("confirmation contradicts the create")
            except (ValueError, RecursionError):
                unknown = FailureKind.PROTOCOL
            else:
                try:
                    await fence.record_provider_id(value.id)
                except CheckpointError:
                    if is_tag:
                        return MutationAttempt.retry(reason(FailureKind.AVAILABILITY))
                return MutationAttempt.branch_result("created", value, _membership_receipt(call, value.id))
    if prior + 1 >= call.max_sends:
        return MutationAttempt.uncertain(
            empty, reason(unknown), _membership_receipt(call, identifier if credential_lost else "")
        )
    return MutationAttempt.retry(reason(unknown))


class CreateAccountOperation:
    """Create a provider record with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the createAccount contract."""
        return CREATE_ACCOUNT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateAccountInput) -> IdempotencyKey:
        """Correlate retries locally with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateAccountInput) -> MutationAttempt[AccountMetadata]:
        """Dispatch the creation and recover a recorded provider identity on retry."""
        return await _create_resource(
            self.client,
            call,
            self.definition(),
            valid=_valid_update_label(input.name) and _valid_account_url(input.account_url),
            path="/accounts",
            field="account",
            fields={"name": input.name, "accountUrl": input.account_url},
            empty=AccountMetadata(),
            project=_account,
            matches=lambda v: v.name == input.name and v.account_url == input.account_url,
        )


class CreateAccountContactOperation:
    """Create a provider record with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the createAccountContact contract."""
        return CREATE_ACCOUNT_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateAccountContactInput) -> IdempotencyKey:
        """Correlate retries locally with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: CreateAccountContactInput
    ) -> MutationAttempt[AccountContactAssociation]:
        """Dispatch the creation and recover a recorded provider identity on retry."""
        return await _create_resource(
            self.client,
            call,
            self.definition(),
            valid=_is_numeric_id(input.account_id)
            and _is_numeric_id(input.contact_id)
            and len(input.job_title.encode()) <= 250
            and not any(c in input.job_title for c in "\r\n"),
            path="/accountContacts",
            field="accountContact",
            fields={"account": input.account_id, "contact": input.contact_id, "jobTitle": input.job_title},
            empty=AccountContactAssociation(),
            project=_account_contact,
            matches=lambda v: (
                v.account_id == input.account_id
                and v.contact_id == input.contact_id
                and v.job_title == input.job_title
            ),
        )


class CreateConnectionOperation:
    """Create a provider record with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the createConnection contract."""
        return CREATE_CONNECTION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateConnectionInput) -> IdempotencyKey:
        """Correlate retries locally with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateConnectionInput) -> MutationAttempt[ConnectionMetadata]:
        """Dispatch the creation and recover a recorded provider identity on retry."""
        return await _create_resource(
            self.client,
            call,
            self.definition(),
            valid=all(_valid_update_label(x) for x in (input.service, input.external_id, input.name))
            and (not input.list_id or _is_numeric_id(input.list_id)),
            path="/connections",
            field="connection",
            fields={
                "service": input.service,
                "externalid": input.external_id,
                "name": input.name,
                **({"listId": input.list_id} if input.list_id else {}),
            },
            empty=ConnectionMetadata(),
            project=_commerce_connection,
            matches=lambda v: (
                v.service == input.service
                and v.external_id == input.external_id
                and v.name == input.name
                and (not input.list_id or v.list_id == input.list_id)
            ),
        )


class CreateDealOperation:
    """Create a provider record with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the createDeal contract."""
        return CREATE_DEAL_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateDealInput) -> IdempotencyKey:
        """Correlate retries locally with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateDealInput) -> MutationAttempt[DealMetadata]:
        """Dispatch the creation and recover a recorded provider identity on retry."""
        return await _create_resource(
            self.client,
            call,
            self.definition(),
            valid=bool(input.title.strip())
            and len(input.title.encode()) <= 250
            and all(_is_numeric_id(x) for x in (input.contact_id, input.pipeline_id, input.stage_id))
            and type(input.value_minor) is int
            and 0 <= input.value_minor < 2**63
            and re.fullmatch(r"[A-Z]{3}", input.currency) is not None,
            path="/deals",
            field="deal",
            fields={
                "title": input.title,
                "contact": input.contact_id,
                "group": input.pipeline_id,
                "stage": input.stage_id,
                "value": input.value_minor,
                "currency": input.currency.lower(),
                "status": 0,
            },
            empty=DealMetadata(),
            project=_deal,
            matches=lambda v: (
                v.title == input.title
                and v.contact_id == input.contact_id
                and v.stage_id == input.stage_id
                and v.value_minor == input.value_minor
                and v.currency.lower() == input.currency.lower()
                and v.status == 0
            ),
        )


class CreateDealNoteOperation:
    """Create a provider record with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the createDealNote contract."""
        return CREATE_DEAL_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateDealNoteInput) -> IdempotencyKey:
        """Correlate retries locally with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateDealNoteInput) -> MutationAttempt[DealNoteMetadata]:
        """Dispatch the creation and recover a recorded provider identity on retry."""
        return await _create_resource(
            self.client,
            call,
            self.definition(),
            valid=_is_numeric_id(input.deal_id)
            and bool(input.text.strip())
            and len(input.text.encode()) <= 100000,
            path=f"/deals/{input.deal_id}/notes",
            field="note",
            fields={"note": input.text},
            empty=DealNoteMetadata(),
            project=_deal_note,
            matches=lambda v: v.deal_id == input.deal_id and v.text == input.text,
            read_path="/notes",
        )


class CreateEcommerceCustomerOperation:
    """Create a provider record with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the createEcommerceCustomer contract."""
        return CREATE_ECOMMERCE_CUSTOMER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateEcommerceCustomerInput) -> IdempotencyKey:
        """Correlate retries locally with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: CreateEcommerceCustomerInput
    ) -> MutationAttempt[EcommerceCustomerMetadata]:
        """Dispatch the creation and recover a recorded provider identity on retry."""
        return await _create_resource(
            self.client,
            call,
            self.definition(),
            valid=_is_numeric_id(input.connection_id)
            and _valid_update_label(input.external_id)
            and _valid_customer_email(input.email),
            path="/ecomCustomers",
            field="ecomCustomer",
            fields={
                "connectionid": input.connection_id,
                "externalid": input.external_id,
                "email": input.email,
            },
            empty=EcommerceCustomerMetadata(),
            project=_customer,
            matches=lambda v: (
                v.connection_id == input.connection_id
                and v.external_id == input.external_id
                and v.email == input.email
            ),
        )


class CreateTagOperation:
    """Create a provider record with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the createTag contract."""
        return CREATE_TAG_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateTagInput) -> IdempotencyKey:
        """Correlate retries locally with the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateTagInput) -> MutationAttempt[TagMetadata]:
        """Dispatch the creation and recover a recorded provider identity on retry."""
        return await _create_resource(
            self.client,
            call,
            self.definition(),
            valid=0 < len(input.name) <= 250
            and all(
                ord(ch) <= 0xFFFF and not 0xD800 <= ord(ch) <= 0xDFFF and ch not in ",\r\n<>\ufffd"
                for ch in input.name
            ),
            path="/tags",
            field="tag",
            fields={"tag": input.name, "tagType": "contact", "description": input.description},
            empty=TagMetadata(),
            project=_tag,
            matches=lambda v: v.name == input.name and v.description == input.description,
        )


class UpsertEcommerceOrderOperation:
    """Create or replace the absolute state of a store order through GraphQL."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated keyed order upsert contract."""
        return UPSERT_ECOMMERCE_ORDER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpsertEcommerceOrderInput) -> IdempotencyKey:
        """Correlate attempts while the connection and store order ID identify the provider record."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: UpsertEcommerceOrderInput
    ) -> MutationAttempt[EcommerceOrderUpsertMetadata]:
        """Write the order and verify its connection, store order ID and email in the confirmation."""

        def failure(kind: FailureKind) -> Failure:
            return Failure(
                kind, "activecampaign", "upsertEcommerceOrder", "ActiveCampaign order upsert failed"
            )

        query = _order_upsert_query(input)
        empty = EcommerceOrderUpsertMetadata()
        if query is None:
            return MutationAttempt.branch_result("defect", empty, Receipt(), failure(FailureKind.VALIDATION))
        response = await self.client._contact_request(
            call, "upsertEcommerceOrder", "POST", "/ecom/graphql", {"query": query}
        )
        status = response.status
        if status == 429:
            return MutationAttempt.retry(failure(FailureKind.RATE_LIMIT), response.delay)
        if status == 503:
            return MutationAttempt.retry(failure(FailureKind.AVAILABILITY), response.delay)
        if not 200 <= status < 300 and (
            response.error
            or (call.context and call.context.attempt > 1)
            or not _is_definite_refusal(status, response.body)
        ):
            return MutationAttempt.retry(failure(FailureKind.TRANSPORT))
        if status != 200:
            return MutationAttempt.branch_result(
                "providerRejected", empty, Receipt(), failure(FailureKind.PROVIDER_REJECTION)
            )
        if response.error:
            return MutationAttempt.retry(failure(FailureKind.TRANSPORT))
        try:
            document = _record(_decode_document(response.body, frozenset()))
            errors = document.get("errors")
            if errors is not None and (not isinstance(errors, list) or errors):
                raise ValueError("GraphQL response contains errors")
            order = _record(_record(document.get("data")).get("upsertorder"))
            connection_id = order.get("connectionid")
            if (
                type(connection_id) not in (int, str)
                or str(connection_id) != str(int(input.connection_id))
                or str(connection_id) != input.connection_id
                or order.get("storeorderid") != input.store_order_id
                or order.get("email") != input.email
            ):
                raise ValueError("order confirmation does not match")
        except (ValueError, RecursionError):
            return MutationAttempt.retry(failure(FailureKind.PROTOCOL))
        metadata = EcommerceOrderUpsertMetadata(
            connection_id=input.connection_id, store_order_id=input.store_order_id, email=input.email
        )
        return MutationAttempt.branch_result(
            "upserted", metadata, _membership_receipt(call, input.store_order_id)
        )


_ORDER_AMOUNT = re.compile(r"(?:0|[1-9][0-9]{0,10})(?:\.[0-9]{1,4})?")
_ORDER_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))"
)
_ORDER_STATUSES = frozenset(
    (
        "PENDING",
        "COMPLETED",
        "ABANDONED",
        "RECOVERED",
        "WAITING",
        "CANCELLED",
        "REFUNDED",
        "FAILED",
        "RETURNED",
        "PENDING_PAYMENT",
    )
)


def _valid_order_timestamp(value: str) -> bool:
    match = _ORDER_TIMESTAMP.fullmatch(value)
    if not match:
        return False
    year, month, day, hour, minute, second, zone_hour, zone_minute = (
        int(part or "0") for part in match.groups()
    )
    try:
        datetime(year, month, day, hour, minute, second, tzinfo=UTC)
    except ValueError:
        return False
    return year >= 2000 and zone_hour <= 24 and zone_minute <= 60


def _order_graphql_string(value: str) -> str:
    # Go's JSON string encoder also escapes HTML characters and JavaScript line separators.
    encoded = json.dumps(value, ensure_ascii=False)
    for character in "<>&\u2028\u2029":
        encoded = encoded.replace(character, f"\\u{ord(character):04x}")
    return encoded


def _order_upsert_query(input: UpsertEcommerceOrderInput) -> str | None:
    if not _is_numeric_id(input.connection_id) or not 1 <= int(input.connection_id) <= 2147483647:
        return None
    if (
        not all(_valid_update_label(value) for value in (input.store_order_id, input.store_customer_id))
        or not _valid_customer_email(input.email)
        or not _valid_order_timestamp(input.created_at)
        or not re.fullmatch("[A-Z]{3}", input.currency)
        or not _ORDER_AMOUNT.fullmatch(input.final_amount)
        or input.creation_source not in ("REAL_TIME", "HISTORICAL")
        or input.status not in _ORDER_STATUSES
    ):
        return None
    connection_id = int(input.connection_id)
    line_fields = ""
    if input.line_items is not None:
        if len(input.line_items) > 100:
            return None
        seen: set[str] = set()
        lines = []
        for item in input.line_items:
            if (
                not all(
                    _valid_update_label(value)
                    for value in (item.store_line_item_id, item.product_store_primary_id, item.name)
                )
                or type(item.quantity) is not int
                or not 1 <= item.quantity <= 100000
                or not _ORDER_AMOUNT.fullmatch(item.price_amount)
                or item.store_line_item_id in seen
            ):
                return None
            seen.add(item.store_line_item_id)
            lines.append(
                f"{{ legacyConnectionId: {connection_id}, "
                f"storeLineItemId: {_order_graphql_string(item.store_line_item_id)}, "
                f"productStorePrimaryId: {_order_graphql_string(item.product_store_primary_id)}, "
                f"name: {_order_graphql_string(item.name)}, "
                f"quantity: {item.quantity}, priceAmount: {item.price_amount} }}"
            )
        line_fields = ", lineItems: [" + ", ".join(lines) + "]"
    return (
        f"mutation {{ upsertOrder(order: {{ legacyConnectionId: {connection_id}, "
        f"storeOrderId: {_order_graphql_string(input.store_order_id)}, "
        f"storeCustomerId: {_order_graphql_string(input.store_customer_id)}, "
        f"email: {_order_graphql_string(input.email)}, "
        f"storeCreatedDate: {_order_graphql_string(input.created_at)}, "
        f"currency: {_order_graphql_string(input.currency)}, "
        f"finalAmount: {input.final_amount}, "
        f"creationSource: {input.creation_source}, "
        f"normalizedStatus: {input.status}{line_fields} "
        "}) { connectionId storeOrderId email } }"
    )
