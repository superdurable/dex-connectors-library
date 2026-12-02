# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Constant Contact reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from datetime import UTC, datetime

import httpx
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

from . import management
from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_CONTACT_DEFINITION
from ._wire import _CONTACT_ID, _decode_contact, _Exchange, _parse_json
from .models import ContactMetadata, GetContactInput


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "constantcontact", "getContact", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[ContactMetadata]:
    return QueryAttempt.branch_result(branch, ContactMetadata(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[ContactMetadata]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve OAuth credentials per call and read bounded contacts."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Constant Contact configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Constant Contact request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_contact(self) -> GetContactOperation:
        """Bind the getContact Query to this client."""
        return GetContactOperation(self)

    def get_segment(self) -> management.GetSegmentOperation:
        """Bind the getSegment operation to this client."""
        return management.GetSegmentOperation(self)

    def list_segments(self) -> management.ListSegmentsOperation:
        """Bind the listSegments operation to this client."""
        return management.ListSegmentsOperation(self)

    def create_segment(self) -> management.CreateSegmentOperation:
        """Bind the createSegment operation to this client."""
        return management.CreateSegmentOperation(self)

    def update_segment(self) -> management.UpdateSegmentOperation:
        """Bind the updateSegment operation to this client."""
        return management.UpdateSegmentOperation(self)

    def delete_segment(self) -> management.DeleteSegmentOperation:
        """Bind the deleteSegment operation to this client."""
        return management.DeleteSegmentOperation(self)

    def get_activity(self) -> management.GetActivityOperation:
        """Bind the getActivity operation to this client."""
        return management.GetActivityOperation(self)

    def list_activities(self) -> management.ListActivitiesOperation:
        """Bind the listActivities operation to this client."""
        return management.ListActivitiesOperation(self)

    def create_contact(self) -> management.CreateContactOperation:
        """Bind the createContact operation to this client."""
        return management.CreateContactOperation(self)

    def list_contacts(self) -> management.ListContactsOperation:
        """Bind the listContacts operation to this client."""
        return management.ListContactsOperation(self)

    def update_contact(self) -> management.UpdateContactOperation:
        """Bind the updateContact operation to this client."""
        return management.UpdateContactOperation(self)

    def delete_contact(self) -> management.DeleteContactOperation:
        """Bind the deleteContact operation to this client."""
        return management.DeleteContactOperation(self)

    def get_contact_list(self) -> management.GetContactListOperation:
        """Bind the getContactList operation to this client."""
        return management.GetContactListOperation(self)

    def list_contact_lists(self) -> management.ListContactListsOperation:
        """Bind the listContactLists operation to this client."""
        return management.ListContactListsOperation(self)

    def create_contact_list(self) -> management.CreateContactListOperation:
        """Bind the createContactList operation to this client."""
        return management.CreateContactListOperation(self)

    def update_contact_list(self) -> management.UpdateContactListOperation:
        """Bind the updateContactList operation to this client."""
        return management.UpdateContactListOperation(self)

    def delete_contact_list(self) -> management.DeleteContactListOperation:
        """Bind the deleteContactList operation to this client."""
        return management.DeleteContactListOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _resolve_token(self, call: Call) -> tuple[str, _Exchange]:
        try:
            credential = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return "", _Exchange(error="credential")
        except (ValueError, LookupError, OSError, AttributeError):
            return "", _Exchange(error="refresh")
        token = credential.access_token.reveal()
        if not is_header_safe_credential(token):
            return "", _Exchange(error="credential")
        return token, _Exchange()

    async def _get(self, call: Call, contact_id: str) -> _Exchange:
        return await self._request(call, "GET", "/contacts/" + contact_id)

    async def _request(
        self, call: Call, method: str, path: str, payload: object = None, *, token: str = ""
    ) -> _Exchange:
        if not token:
            token, exchange = await self._resolve_token(call)
            if exchange.error:
                return exchange
        headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
        content = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            content = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers=headers,
                content=content,
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetContactOperation:
    """Read a contact's selected identity and email fields."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: GetContactInput) -> QueryAttempt[ContactMetadata]:
        """Read one contact and classify Go-compatible provider outcomes."""
        if not isinstance(input, GetContactInput) or _CONTACT_ID.fullmatch(input.contact_id) is None:
            return _branch("defect", FailureKind.VALIDATION, "contact ID must be a UUID")
        exchange = await self.client._get(call, input.contact_id)
        if exchange.error == "credential":
            return _branch(
                "defect",
                FailureKind.AUTHENTICATION,
                "Constant Contact credentials are unavailable or invalid",
            )
        if exchange.error == "refresh":
            return _retry(FailureKind.AVAILABILITY, "Constant Contact credentials could not be refreshed")
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Constant Contact request failed")
        if exchange.status == 429:
            return _retry(
                FailureKind.RATE_LIMIT, "Constant Contact rate limited the request", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Constant Contact is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "Constant Contact did not find the contact")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Constant Contact rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Constant Contact response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Constant Contact response was interrupted")
        try:
            result = _decode_contact(_parse_json(exchange.body))
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Constant Contact returned invalid JSON")
        return QueryAttempt.branch_result("found", result, Receipt())
