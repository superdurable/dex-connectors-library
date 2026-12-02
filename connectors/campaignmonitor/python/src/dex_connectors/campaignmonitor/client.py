# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated Campaign Monitor reads with Go-compatible decisions."""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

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
from ._generated.definitions import LIST_CLIENTS_DEFINITION
from .models import ClientMetadata, ClientsList, ListClientsInput

if TYPE_CHECKING:
    from . import management


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    retry_after: float = 0
    body: bytes = b""
    error: str = ""


@dataclass(frozen=True, slots=True)
class _Outcome:
    """One classified provider failure or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self) -> QueryAttempt[ClientsList]:
        """Apply this decision to an empty client list."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, ClientsList(), Receipt(), self.failure)


def _failure(branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "campaignmonitor", "listClients", message))


class Client:
    """Resolve the account key per call and bound each provider response."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Campaign Monitor configuration and credential source are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Campaign Monitor response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Campaign Monitor timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_clients(self) -> ListClientsOperation:
        """Bind the client discovery Query."""
        return ListClientsOperation(self)

    def list_campaigns(self) -> management.ListCampaignsOperation:
        """List draft, scheduled, or sent campaigns for one client."""
        from .management import ListCampaignsOperation

        return ListCampaignsOperation(self)

    def get_campaign_summary(self) -> management.GetCampaignSummaryOperation:
        """Read sent campaign result counts."""
        from .management import GetCampaignSummaryOperation

        return GetCampaignSummaryOperation(self)

    def create_draft_campaign(self) -> management.CreateDraftCampaignOperation:
        """Create a draft campaign with hosted HTML and selected recipients."""
        from .management import CreateDraftCampaignOperation

        return CreateDraftCampaignOperation(self)

    def send_campaign(self) -> management.SendCampaignOperation:
        """Send or schedule an existing draft campaign in the client's timezone."""
        from .management import SendCampaignOperation

        return SendCampaignOperation(self)

    def send_campaign_preview(self) -> management.SendCampaignPreviewOperation:
        """Send a draft campaign preview to selected addresses."""
        from .management import SendCampaignPreviewOperation

        return SendCampaignPreviewOperation(self)

    def unschedule_campaign(self) -> management.UnscheduleCampaignOperation:
        """Move a scheduled campaign back to drafts."""
        from .management import UnscheduleCampaignOperation

        return UnscheduleCampaignOperation(self)

    def delete_campaign(self) -> management.DeleteCampaignOperation:
        """Delete a campaign by ID."""
        from .management import DeleteCampaignOperation

        return DeleteCampaignOperation(self)

    def list_segments(self) -> management.ListSegmentsOperation:
        """List segment IDs and names for one subscriber list."""
        from .management import ListSegmentsOperation

        return ListSegmentsOperation(self)

    def get_segment(self) -> management.GetSegmentOperation:
        """Read a segment's title, list, rules, and active count."""
        from .management import GetSegmentOperation

        return GetSegmentOperation(self)

    def create_segment(self) -> management.CreateSegmentOperation:
        """Create a segment with optional rule groups."""
        from .management import CreateSegmentOperation

        return CreateSegmentOperation(self)

    def update_segment(self) -> management.UpdateSegmentOperation:
        """Replace a segment's title and optionally its complete rule groups."""
        from .management import UpdateSegmentOperation

        return UpdateSegmentOperation(self)

    def delete_segment(self) -> management.DeleteSegmentOperation:
        """Delete one segment by ID."""
        from .management import DeleteSegmentOperation

        return DeleteSegmentOperation(self)

    def get_list(self) -> management.GetListOperation:
        """Read one subscriber list's settings."""
        from .management import GetListOperation

        return GetListOperation(self)

    def create_list(self) -> management.CreateListOperation:
        """Create a subscriber list for one client."""
        from .management import CreateListOperation

        return CreateListOperation(self)

    def update_list(self) -> management.UpdateListOperation:
        """Replace one list's basic settings without suppression-list scrubbing."""
        from .management import UpdateListOperation

        return UpdateListOperation(self)

    def delete_list(self) -> management.DeleteListOperation:
        """Delete one subscriber list by ID."""
        from .management import DeleteListOperation

        return DeleteListOperation(self)

    def list_subscribers(self) -> management.ListSubscribersOperation:
        """List one page of subscribers in a selected list state."""
        from .management import ListSubscribersOperation

        return ListSubscribersOperation(self)

    def list_subscriber_lists(self) -> management.ListSubscriberListsOperation:
        """List subscriber list IDs and names for one client."""
        from .management import ListSubscriberListsOperation

        return ListSubscriberListsOperation(self)

    def get_subscriber(self) -> management.GetSubscriberOperation:
        """Read one subscriber's email, name, and state."""
        from .management import GetSubscriberOperation

        return GetSubscriberOperation(self)

    def upsert_subscriber(self) -> management.UpsertSubscriberOperation:
        """Add a subscriber or replace the existing subscriber's name."""
        from .management import UpsertSubscriberOperation

        return UpsertSubscriberOperation(self)

    def update_subscriber(self) -> management.UpdateSubscriberOperation:
        """Replace one existing subscriber's name without resubscribing."""
        from .management import UpdateSubscriberOperation

        return UpdateSubscriberOperation(self)

    def delete_subscriber(self) -> management.DeleteSubscriberOperation:
        """Mark one active subscriber deleted in a list."""
        from .management import DeleteSubscriberOperation

        return DeleteSubscriberOperation(self)

    def unsubscribe_subscriber(self) -> management.UnsubscribeSubscriberOperation:
        """Unsubscribe one active subscriber and apply the list's suppression policy."""
        from .management import UnsubscribeSubscriberOperation

        return UnsubscribeSubscriberOperation(self)

    async def aclose(self) -> None:
        """Close the transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call) -> Any:
        """Fetch client JSON or classify a provider failure."""
        result = await self._request(call, "GET", "/clients.json")
        if result.error == "credential":
            return _failure(
                "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable or invalid"
            )
        if result.error == "request":
            return _Outcome(
                "",
                Failure(
                    FailureKind.TRANSPORT, "campaignmonitor", "listClients", "Campaign Monitor request failed"
                ),
                True,
            )
        if result.status == 429 or result.status == 408 or result.status >= 500:
            kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
            return _Outcome(
                "",
                Failure(kind, "campaignmonitor", "listClients", "Campaign Monitor asked to retry the read"),
                True,
                result.retry_after,
            )
        if result.status != 200:
            return _failure(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Campaign Monitor rejected HTTP {result.status}",
            )
        if result.error == "too_large":
            return _failure(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Campaign Monitor response exceeded the configured limit",
            )
        if result.error:
            return _Outcome(
                "",
                Failure(
                    FailureKind.TRANSPORT,
                    "campaignmonitor",
                    "listClients",
                    "Campaign Monitor response was interrupted",
                ),
                True,
            )
        try:
            return json.loads(result.body)
        except ValueError:
            return _failure("invalidResponse", FailureKind.PROTOCOL, "Campaign Monitor returned invalid JSON")

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
            if not is_header_safe_credential(api_key):
                return _Exchange(error="credential")
        except Exception:
            return _Exchange(error="credential")
        basic = base64.b64encode((api_key + ":").encode("utf-8")).decode("ascii")
        headers = {"Accept": "application/json", "Authorization": "Basic " + basic}
        if payload is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers=headers,
                json=payload,
            )
            response, _ = await send_traced(self.http_client, request)
        except (httpx.HTTPError, ProviderTransportError, ValueError, TypeError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                return _Exchange(response.status_code, retry_after, body)
            except BodyTooLargeError:
                return _Exchange(response.status_code, retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(response.status_code, retry_after, error="interrupted")
        finally:
            await response.aclose()


class ListClientsOperation:
    """Read client IDs and names from Campaign Monitor."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_CLIENTS_DEFINITION

    async def invoke(self, call: Call, input: ListClientsInput) -> QueryAttempt[ClientsList]:
        """Read clients or select a Go-compatible optional branch."""
        if not isinstance(input, ListClientsInput):
            return _failure("defect", FailureKind.VALIDATION, "client list input is invalid").with_empty()
        response = await self.client.get(call)
        if isinstance(response, _Outcome):
            return response.with_empty()
        if not isinstance(response, list):
            return _failure(
                "invalidResponse", FailureKind.PROTOCOL, "Campaign Monitor returned invalid JSON"
            ).with_empty()
        clients = []
        for item in response:
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("ClientID"), str)
                or not item["ClientID"]
                or not isinstance(item.get("Name"), str)
                or not item["Name"]
            ):
                return _failure(
                    "invalidResponse", FailureKind.PROTOCOL, "Campaign Monitor returned invalid JSON"
                ).with_empty()
            clients.append(ClientMetadata(item["ClientID"], item["Name"]))
        return QueryAttempt.branch_result("listed", ClientsList(tuple(clients)), Receipt())
