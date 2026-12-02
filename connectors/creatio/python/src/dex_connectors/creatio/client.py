# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Creatio OData contact lookup with renewable client credentials."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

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
    resolve_credential,
)
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver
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
from ._generated.definitions import GET_CONTACT_DEFINITION
from ._generated.refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from .models import ContactSummary, GetContactInput

_CONTACT_UUID = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded OData response or local failure class."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "creatio", "getContact", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[ContactSummary]:
    return QueryAttempt.branch_result(branch, ContactSummary(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[ContactSummary]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _decode_contact(body: bytes, requested_id: str) -> tuple[ContactSummary | None, bool]:
    try:
        document: Any = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return None, False
    if not isinstance(document, dict) or not isinstance(document.get("value"), list):
        return None, False
    records = document["value"]
    if not records:
        return None, True
    if len(records) != 1 or not isinstance(records[0], dict):
        return None, False
    record = records[0]
    contact_id, name, email = record.get("Id"), record.get("Name"), record.get("Email")
    if (
        not isinstance(contact_id, str)
        or not _CONTACT_UUID.fullmatch(contact_id)
        or contact_id.lower() != requested_id.lower()
        or not isinstance(name, str)
        or not name.strip()
        or email is not None and not isinstance(email, str)
    ):
        return None, False
    return ContactSummary(contact_id, name, email or ""), True


if TYPE_CHECKING:
    from . import management


class Client:
    """Resolve Creatio tokens and send bounded OData requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Creatio configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Creatio request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        token_endpoint = validate_base_url(config.token_endpoint)
        parsed = urlsplit(token_endpoint)
        if not parsed.path.endswith("/connect/token") or parsed.query or parsed.fragment:
            raise ValueError("Creatio Identity Service token URL must end in /connect/token")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self.refresh_driver = ManifestCredentialRefreshDriver[Credentials](
            "Creatio", AUTHORIZATION, CREDENTIAL_FIELDS, self.http_client,
            settings={"tokenEndpoint": token_endpoint},
        )

    def get_contact(self) -> GetContactOperation:
        """Bind the getContact Query to this client."""
        return GetContactOperation(self)

    def get_lead(self) -> management.GetLeadOperation:
        """Bind the get lead operation."""
        from .management import GetLeadOperation

        return GetLeadOperation(self)

    def list_leads(self) -> management.ListLeadsOperation:
        """Bind the list leads operation."""
        from .management import ListLeadsOperation

        return ListLeadsOperation(self)

    def create_lead(self) -> management.CreateLeadOperation:
        """Bind the create lead operation."""
        from .management import CreateLeadOperation

        return CreateLeadOperation(self)

    def update_lead(self) -> management.UpdateLeadOperation:
        """Bind the update lead operation."""
        from .management import UpdateLeadOperation

        return UpdateLeadOperation(self)

    def delete_lead(self) -> management.DeleteLeadOperation:
        """Bind the delete lead operation."""
        from .management import DeleteLeadOperation

        return DeleteLeadOperation(self)

    def get_account(self) -> management.GetAccountOperation:
        """Bind the get account operation."""
        from .management import GetAccountOperation

        return GetAccountOperation(self)

    def list_accounts(self) -> management.ListAccountsOperation:
        """Bind the list accounts operation."""
        from .management import ListAccountsOperation

        return ListAccountsOperation(self)

    def create_account(self) -> management.CreateAccountOperation:
        """Bind the create account operation."""
        from .management import CreateAccountOperation

        return CreateAccountOperation(self)

    def update_account(self) -> management.UpdateAccountOperation:
        """Bind the update account operation."""
        from .management import UpdateAccountOperation

        return UpdateAccountOperation(self)

    def delete_account(self) -> management.DeleteAccountOperation:
        """Bind the delete account operation."""
        from .management import DeleteAccountOperation

        return DeleteAccountOperation(self)

    def get_opportunity(self) -> management.GetOpportunityOperation:
        """Bind the get opportunity operation."""
        from .management import GetOpportunityOperation

        return GetOpportunityOperation(self)

    def list_opportunities(self) -> management.ListOpportunitiesOperation:
        """Bind the list opportunities operation."""
        from .management import ListOpportunitiesOperation

        return ListOpportunitiesOperation(self)

    def create_opportunity(self) -> management.CreateOpportunityOperation:
        """Bind the create opportunity operation."""
        from .management import CreateOpportunityOperation

        return CreateOpportunityOperation(self)

    def update_opportunity(self) -> management.UpdateOpportunityOperation:
        """Bind the update opportunity operation."""
        from .management import UpdateOpportunityOperation

        return UpdateOpportunityOperation(self)

    def delete_opportunity(self) -> management.DeleteOpportunityOperation:
        """Bind the delete opportunity operation."""
        from .management import DeleteOpportunityOperation

        return DeleteOpportunityOperation(self)

    def get_activity(self) -> management.GetActivityOperation:
        """Bind the get activity operation."""
        from .management import GetActivityOperation

        return GetActivityOperation(self)

    def list_activities(self) -> management.ListActivitiesOperation:
        """Bind the list activities operation."""
        from .management import ListActivitiesOperation

        return ListActivitiesOperation(self)

    def create_activity(self) -> management.CreateActivityOperation:
        """Bind the create activity operation."""
        from .management import CreateActivityOperation

        return CreateActivityOperation(self)

    def update_activity(self) -> management.UpdateActivityOperation:
        """Bind the update activity operation."""
        from .management import UpdateActivityOperation

        return UpdateActivityOperation(self)

    def delete_activity(self) -> management.DeleteActivityOperation:
        """Bind the delete activity operation."""
        from .management import DeleteActivityOperation

        return DeleteActivityOperation(self)

    def list_contacts(self) -> management.ListContactsOperation:
        """Bind the list contacts operation."""
        from .management import ListContactsOperation

        return ListContactsOperation(self)

    def create_contact(self) -> management.CreateContactOperation:
        """Bind the create contact operation."""
        from .management import CreateContactOperation

        return CreateContactOperation(self)

    def update_contact(self) -> management.UpdateContactOperation:
        """Bind the update contact operation."""
        from .management import UpdateContactOperation

        return UpdateContactOperation(self)

    def delete_contact(self) -> management.DeleteContactOperation:
        """Bind the delete contact operation."""
        from .management import DeleteContactOperation

        return DeleteContactOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client only when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, contact_id: str) -> _Exchange:
        """Resolve a renewable token and send one bounded Contact query."""
        token = await self.resolve_access_token(call)
        if isinstance(token, _Exchange):
            return token
        response = await self.send_odata(
            token, "GET", "/0/odata/Contact",
            query={"$filter": "Id eq " + contact_id, "$select": "Id,Name,Email", "$top": "1"},
        )
        if response.error == "echo":
            return _Exchange(response.status, error="credential")
        return response

    async def resolve_access_token(self, call: Call) -> str | _Exchange:
        """Resolve the current header-safe OData token using the manifest refresh contract."""
        try:
            credentials = await resolve_credential(self.credentials, call, self.refresh_driver)
        except ReauthorizationRequiredError:
            return _Exchange(error="credential")
        except Exception:
            return _Exchange(error="refresh")
        try:
            token = credentials.access_token.reveal()
        except (AttributeError, ValueError):
            return _Exchange(error="credential")
        return token if is_header_safe_credential(token) else _Exchange(error="credential")

    async def send_odata(
        self, token: str, method: str, path: str, fields: dict[str, str] | None = None,
        *, query: dict[str, str] | None = None,
    ) -> _Exchange:
        """Send a bounded request and discard a response that echoes the active token."""
        headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
        content = None if fields is None else json.dumps(fields, separators=(",", ":")).encode()
        if content is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, params=query, headers=headers, content=content,
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(response.status_code, b"", retry_after, "too_large")
            except ProviderTransportError:
                return _Exchange(response.status_code, b"", retry_after, "interrupted")
            if token.encode() in body:
                return _Exchange(response.status_code, error="echo")
            return _Exchange(response.status_code, body, retry_after)
        finally:
            await response.aclose()


class GetContactOperation:
    """Read one Creatio contact through OData 4."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: GetContactInput) -> QueryAttempt[ContactSummary]:
        """Classify token, transport, HTTP, and OData outcomes."""
        if not _CONTACT_UUID.fullmatch(input.contact_id):
            return _branch("defect", FailureKind.VALIDATION, "Creatio contact UUID is invalid")
        exchange = await self.client.get(call, input.contact_id)
        if exchange.error == "credential":
            return _branch("defect", FailureKind.AUTHENTICATION, "Creatio connection needs authorization")
        if exchange.error == "refresh":
            return _retry(FailureKind.TRANSPORT, "Creatio credential minting failed")
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Creatio request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Creatio rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Creatio is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "Creatio contact was not found")
        if exchange.status != 200:
            return _branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Creatio rejected HTTP {exchange.status}"
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Creatio response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Creatio response was interrupted")
        contact, valid = _decode_contact(exchange.body, input.contact_id)
        if not valid:
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Creatio returned invalid contact JSON")
        if contact is None:
            return _branch("notFound", FailureKind.NOT_FOUND, "Creatio contact was not found")
        return QueryAttempt.branch_result("found", contact, Receipt())
