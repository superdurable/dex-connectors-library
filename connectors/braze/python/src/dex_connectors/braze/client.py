# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Braze REST operations with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from ipaddress import ip_address
from typing import Any, TypeVar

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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    DELETE_USER_PROFILE_DEFINITION,
    GET_USER_PROFILE_DEFINITION,
    LIST_CAMPAIGNS_DEFINITION,
    LIST_CANVASES_DEFINITION,
    LIST_SEGMENTS_DEFINITION,
    TRIGGER_CAMPAIGN_SEND_DEFINITION,
    TRIGGER_CANVAS_SEND_DEFINITION,
    UPDATE_USER_PROFILE_DEFINITION,
)
from .models import (
    CampaignIdentity,
    CampaignsList,
    CanvasesList,
    CanvasIdentity,
    DeleteUserProfileInput,
    GetUserProfileInput,
    ListCampaignsInput,
    ListCanvasesInput,
    ListSegmentsInput,
    SegmentIdentity,
    SegmentsList,
    TargetedSendResult,
    TriggerCampaignSendInput,
    TriggerCanvasSendInput,
    UpdateUserProfileInput,
    UserDeleteResult,
    UserProfile,
    UserWriteResult,
)

FIELDS_TO_EXPORT = ("external_id", "braze_id", "first_name", "last_name", "email")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "braze", "getUserProfile", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[UserProfile]:
    return QueryAttempt.branch_result(branch, UserProfile(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[UserProfile]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve one REST API key per call and execute bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Braze configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Braze request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_user_profile(self) -> GetUserProfileOperation:
        """Bind the getUserProfile Query to this client."""
        return GetUserProfileOperation(self)

    def update_user_profile(self) -> UpdateUserProfileOperation:
        """Submit absolute attributes for one Braze profile."""
        return UpdateUserProfileOperation(self)

    def delete_user_profile(self) -> DeleteUserProfileOperation:
        """Queue deletion of one Braze profile."""
        return DeleteUserProfileOperation(self)

    def list_campaigns(self) -> ListCampaignsOperation:
        """List one page of Braze campaign identities."""
        return ListCampaignsOperation(self)

    def list_canvases(self) -> ListCanvasesOperation:
        """List one page of Braze Canvas identities."""
        return ListCanvasesOperation(self)

    def list_segments(self) -> ListSegmentsOperation:
        """List one page of Braze segment identities."""
        return ListSegmentsOperation(self)

    def trigger_campaign_send(self) -> TriggerCampaignSendOperation:
        """Dispatch one Braze campaign to an existing user."""
        return TriggerCampaignSendOperation(self)

    def trigger_canvas_send(self) -> TriggerCanvasSendOperation:
        """Dispatch one Braze Canvas to an existing user."""
        return TriggerCanvasSendOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _resolve_token(self, call: Call) -> str | None:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.rest_api_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError, ReauthorizationRequiredError):
            return None
        return token if is_header_safe_credential(token) else None

    async def _request(self, call: Call, method: str, path: str, payload: bytes | None = None) -> _Exchange:
        token = await self._resolve_token(call)
        if token is None:
            return _Exchange(error="credential")
        return await self._send(token, method, path, payload)

    async def _send(
        self, token: str, method: str, path: str, payload: bytes | None, deadline: datetime | None = None
    ) -> _Exchange:
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + token,
                },
                content=payload,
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


class GetUserProfileOperation:
    """Read one Braze user's selected identity and contact fields."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_USER_PROFILE_DEFINITION

    async def invoke(self, call: Call, input: GetUserProfileInput) -> QueryAttempt[UserProfile]:
        """Classify profile exports the same way as the Go implementation."""
        if (
            not isinstance(input, GetUserProfileInput)
            or not isinstance(input.external_id, str)
            or not input.external_id.strip()
            or any(0xD800 <= ord(character) <= 0xDFFF for character in input.external_id)
            or len(input.external_id.encode("utf-8")) > 987
        ):
            return _branch(
                "defect",
                FailureKind.VALIDATION,
                "external ID must be a nonempty UTF-8 value of at most 987 bytes",
            )
        exchange = await self.client._request(
            call,
            "POST",
            "/users/export/ids",
            _json_body({"external_ids": [input.external_id], "fields_to_export": FIELDS_TO_EXPORT}),
        )
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Braze credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Braze profile request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Braze rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(FailureKind.AVAILABILITY, "Braze is temporarily unavailable", exchange.retry_after)
        if exchange.status not in (200, 201):
            return _branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Braze rejected HTTP {exchange.status}"
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Braze response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Braze response was interrupted")
        try:
            raw: Any = json.loads(exchange.body)
            if (
                not isinstance(raw, dict)
                or raw.get("message") != "success"
                or not isinstance(raw.get("users"), list)
            ):
                raise ValueError("invalid profile envelope")
            users = raw["users"]
            if len(users) > 1:
                raise ValueError("unexpected profile count")
            if not users:
                return _branch("notFound", FailureKind.NOT_FOUND, "Braze did not find the user")
            user = users[0]
            if not isinstance(user, dict) or user.get("external_id") != input.external_id:
                raise ValueError("returned external ID differs")
            values = [user.get(field) for field in ("braze_id", "first_name", "last_name", "email")]
            if not all(value is None or isinstance(value, str) for value in values):
                raise ValueError("invalid profile field")
            profile = UserProfile(input.external_id, *(value or "" for value in values))
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Braze returned an invalid profile response"
            )
        return QueryAttempt.branch_result("found", profile, Receipt())


class UpdateUserProfileOperation:
    """Submit absolute attributes for one Braze profile."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the safe profile update contract."""
        return UPDATE_USER_PROFILE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateUserProfileInput) -> IdempotencyKey:
        """Keep the logical update identity stable across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateUserProfileInput) -> MutationAttempt[UserWriteResult]:
        """Submit only supplied attributes and require an acknowledgment."""
        operation = "updateUserProfile"
        attributes = {
            name: value
            for name, value in (
                ("first_name", input.first_name),
                ("last_name", input.last_name),
                ("email", input.email),
            )
            if value is not None
        }
        if not _valid_external_id(input.external_id) or not attributes:
            return _mutation_branch(
                operation,
                UserWriteResult(),
                "defect",
                FailureKind.VALIDATION,
                "external ID and at least one attribute are required",
            )
        if input.email is not None and not _plain_address(input.email):
            return _mutation_branch(
                operation,
                UserWriteResult(),
                "defect",
                FailureKind.VALIDATION,
                "email must be a plain address",
            )
        payload = _json_body({"attributes": [{"external_id": input.external_id, **attributes}]})
        if len(payload) > 1 << 20:
            return _mutation_branch(
                operation,
                UserWriteResult(),
                "defect",
                FailureKind.VALIDATION,
                "profile update is invalid or too large",
            )
        return await _safe_write(
            self.client,
            call,
            operation,
            "/users/track",
            payload,
            "accepted",
            UserWriteResult(),
            partial(_decode_update, input.external_id),
        )


class DeleteUserProfileOperation:
    """Queue permanent deletion of one profile by external ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the safe profile deletion contract."""
        return DELETE_USER_PROFILE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteUserProfileInput) -> IdempotencyKey:
        """Keep the logical deletion identity stable across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteUserProfileInput) -> MutationAttempt[UserDeleteResult]:
        """Request deletion and report whether Braze matched the profile."""
        operation = "deleteUserProfile"
        if not _valid_external_id(input.external_id):
            return _mutation_branch(
                operation,
                UserDeleteResult(),
                "defect",
                FailureKind.VALIDATION,
                "external ID must be a nonempty UTF-8 value of at most 987 bytes",
            )
        return await _safe_write(
            self.client,
            call,
            operation,
            "/users/delete",
            _json_body({"external_ids": [input.external_id]}),
            "deleted",
            UserDeleteResult(),
            partial(_decode_delete, input.external_id),
        )


class ListCampaignsOperation:
    """Read one page of Braze campaign identities."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the campaign list Query contract."""
        return LIST_CAMPAIGNS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignsInput) -> QueryAttempt[CampaignsList]:
        """Fetch the specified zero-based page."""
        return await _list_page(
            self.client,
            call,
            "listCampaigns",
            "/campaigns/list",
            input.page,
            "campaigns",
            CampaignsList(),
            _campaigns,
        )


class ListCanvasesOperation:
    """Read one page of Braze Canvas identities."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the Canvas list Query contract."""
        return LIST_CANVASES_DEFINITION

    async def invoke(self, call: Call, input: ListCanvasesInput) -> QueryAttempt[CanvasesList]:
        """Fetch the specified zero-based page."""
        return await _list_page(
            self.client,
            call,
            "listCanvases",
            "/canvas/list",
            input.page,
            "canvases",
            CanvasesList(),
            _canvases,
        )


class ListSegmentsOperation:
    """Read one page of Braze segment identities and tracking settings."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the segment list Query contract."""
        return LIST_SEGMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListSegmentsInput) -> QueryAttempt[SegmentsList]:
        """Fetch the specified zero-based page."""
        return await _list_page(
            self.client,
            call,
            "listSegments",
            "/segments/list",
            input.page,
            "segments",
            SegmentsList(),
            _segments,
        )


class TriggerCampaignSendOperation:
    """Send one dashboard-configured Braze campaign to an existing user."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the limited-send campaign contract."""
        return TRIGGER_CAMPAIGN_SEND_DEFINITION

    def idempotency_key(self, call_id: CallID, input: TriggerCampaignSendInput) -> IdempotencyKey:
        """Identify one logical dispatch across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: TriggerCampaignSendInput
    ) -> MutationAttempt[TargetedSendResult]:
        """Dispatch the campaign to the specified existing external user."""
        operation = "triggerCampaignSend"
        if not _valid_message_id(input.campaign_id) or not _valid_external_id(input.external_id):
            return _mutation_branch(
                operation,
                TargetedSendResult(),
                "defect",
                FailureKind.VALIDATION,
                "campaign ID and existing external user ID are required",
            )
        payload = _json_body(
            {
                "campaign_id": input.campaign_id,
                "recipients": [{"external_user_id": input.external_id, "send_to_existing_only": True}],
            }
        )
        return await _targeted_send(
            self.client, call, operation, "/campaigns/trigger/send", payload, self.definition()
        )


class TriggerCanvasSendOperation:
    """Send one dashboard-configured Braze Canvas to an existing user."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the limited-send Canvas contract."""
        return TRIGGER_CANVAS_SEND_DEFINITION

    def idempotency_key(self, call_id: CallID, input: TriggerCanvasSendInput) -> IdempotencyKey:
        """Identify one logical dispatch across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: TriggerCanvasSendInput) -> MutationAttempt[TargetedSendResult]:
        """Dispatch the Canvas to the specified external user."""
        operation = "triggerCanvasSend"
        if not _valid_message_id(input.canvas_id) or not _valid_external_id(input.external_id):
            return _mutation_branch(
                operation,
                TargetedSendResult(),
                "defect",
                FailureKind.VALIDATION,
                "Canvas ID and existing external user ID are required",
            )
        payload = _json_body(
            {
                "canvas_id": input.canvas_id,
                "recipients": [{"external_user_id": input.external_id}],
            }
        )
        return await _targeted_send(
            self.client, call, operation, "/canvas/trigger/send", payload, self.definition()
        )


Output = TypeVar("Output")
Document = dict[str, object]
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})
_JSON_ESCAPES = str.maketrans(
    {
        **{character: f"\\u{ord(character):04x}" for character in "&<>\u2028\u2029"},
        **dict.fromkeys(map(chr, range(0xD800, 0xE000)), "\\ufffd"),
    }
)
_EMAIL_ATOM = re.compile(r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~\u0080-\U0010ffff-]+")


async def _list_page(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    page: int,
    resource: str,
    empty: Output,
    decode: Callable[[Document], Output],
) -> QueryAttempt[Output]:
    if type(page) is not int or not 0 <= page < 1 << 63:
        return _query_branch(operation, empty, "defect", FailureKind.VALIDATION, "page must be non-negative")
    response = await client._request(call, "GET", f"{path}?page={page}")
    if response.error == "credential":
        return _query_branch(
            operation,
            empty,
            "defect",
            FailureKind.AUTHENTICATION,
            "Braze credentials are unavailable or invalid",
        )
    if response.error == "request":
        return QueryAttempt.retry(
            _operation_failure(operation, FailureKind.TRANSPORT, f"Braze {resource} request failed")
        )
    transient = _transient_status(response.status)
    if transient:
        kind, message = transient
        return QueryAttempt.retry(_operation_failure(operation, kind, message), response.retry_after)
    if response.status != 200:
        return _query_branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Braze rejected HTTP {response.status}",
        )
    if response.error == "too_large":
        return _query_branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Braze response exceeded the configured limit",
        )
    if response.error:
        return QueryAttempt.retry(
            _operation_failure(operation, FailureKind.TRANSPORT, "Braze response was interrupted")
        )
    try:
        return QueryAttempt.branch_result("listed", decode(_successful_document(response.body)), Receipt())
    except ValueError:
        return _query_branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.PROTOCOL,
            f"Braze returned invalid {resource} JSON",
        )


async def _safe_write(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    payload: bytes,
    success: str,
    empty: Output,
    decode: Callable[[Document], Output],
) -> MutationAttempt[Output]:
    response = await client._request(call, "POST", path, payload)
    attempt = call.context.attempt if call.context is not None else 1
    if response.error == "credential":
        if attempt > 1:
            return _mutation_retry(
                operation, FailureKind.TRANSPORT, "an earlier Braze write remains unconfirmed"
            )
        return _mutation_branch(
            operation,
            empty,
            "defect",
            FailureKind.AUTHENTICATION,
            "Braze credentials are unavailable or invalid",
        )
    if response.error == "request":
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Braze response is unavailable")
    transient = _transient_status(response.status)
    if transient:
        kind, message = transient
        return _mutation_retry(operation, kind, message, response.retry_after)
    if response.status != 201:
        if attempt == 1 and _definite_refusal(response):
            return _mutation_branch(
                operation,
                empty,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Braze rejected HTTP {response.status}",
            )
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Braze write outcome is unknown")
    if response.error == "too_large":
        return _mutation_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, "Braze response exceeded the configured limit"
        )
    if response.error:
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Braze response was interrupted")
    try:
        return MutationAttempt.branch_result(success, decode(_successful_document(response.body)), Receipt())
    except ValueError:
        return _mutation_retry(
            operation, FailureKind.PROTOCOL, "Braze returned an invalid write acknowledgment"
        )


async def _targeted_send(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    payload: bytes,
    definition: MutationDefinition,
) -> MutationAttempt[TargetedSendResult]:
    empty = TargetedSendResult()
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(
            operation, empty, "defect", FailureKind.LOCAL_DEFECT, "send fence could not be constructed"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _mutation_retry(operation, FailureKind.TRANSPORT, "dispatch checkpoint could not be trusted")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _send_uncertain(
            operation, FailureKind.TRANSPORT, "an earlier message may have been dispatched"
        )
    token = await client._resolve_token(call)
    if token is None:
        return _mutation_branch(
            operation,
            empty,
            "defect",
            FailureKind.AUTHENTICATION,
            "Braze credentials are unavailable or invalid",
        )
    prior = decision.prior_send_upper_bound
    is_final_send = prior + 1 >= call.max_sends
    try:
        response = await fence.dispatch(partial(client._send, token, "POST", path, payload))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _mutation_retry(operation, FailureKind.AVAILABILITY, "send dispatch was not recorded or sent")
    except WriteWindowTimeoutError:
        return _unknown_send(operation, is_final_send)
    if response.status in (429, 503):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "send retry checkpoint failed")
        return _mutation_retry(
            operation, FailureKind.RATE_LIMIT, "Braze asked to retry the send", response.retry_after
        )
    if response.error or response.status == 408 or response.status >= 500:
        return _unknown_send(operation, is_final_send)
    if response.status != 201:
        if prior or not _definite_refusal(response):
            return _mutation_retry(
                "targeted_sends", FailureKind.TRANSPORT, "provider write outcome is unknown"
            )
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _mutation_retry(
                "targeted_sends", FailureKind.TRANSPORT, "provider write outcome is unknown"
            )
        return _mutation_branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Braze rejected HTTP {response.status}",
        )
    try:
        document = _successful_document(response.body)
        dispatch_id = _field(document, "dispatch_id")
        if not isinstance(dispatch_id, str) or not dispatch_id:
            raise ValueError
    except ValueError:
        message = "Braze accepted a send but its dispatch ID could not be confirmed"
        if is_final_send:
            return _send_uncertain(operation, FailureKind.PROTOCOL, message)
        return _mutation_retry(operation, FailureKind.PROTOCOL, message)
    return MutationAttempt.branch_result("sent", TargetedSendResult(dispatch_id), Receipt())


def _unknown_send(operation: str, is_final_send: bool) -> MutationAttempt[TargetedSendResult]:
    if is_final_send:
        return _send_uncertain(
            operation, FailureKind.TRANSPORT, "send outcome is unknown after bounded sends"
        )
    return _mutation_retry(operation, FailureKind.TRANSPORT, "send outcome is unknown")


def _send_uncertain(operation: str, kind: FailureKind, message: str) -> MutationAttempt[TargetedSendResult]:
    return MutationAttempt.uncertain(
        TargetedSendResult(), _operation_failure(operation, kind, message), Receipt()
    )


def _transient_status(status: int) -> tuple[FailureKind, str] | None:
    if status == 429:
        return FailureKind.RATE_LIMIT, "Braze rate limited the request"
    if status == 408 or status >= 500:
        return FailureKind.AVAILABILITY, "Braze is temporarily unavailable"
    return None


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    document = _document(response.body)
    if document.get("success") is True:
        return False
    if any(document.get(field) not in (None, {}, []) for field in ("data", "result", "results")):
        return False
    return any(
        document.get(field) not in (None, "", [], {})
        for field in ("code", "message", "error", "errors", "errorInfo")
    )


def _json_body(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":")).translate(_JSON_ESCAPES).encode("utf-8")
    )


def _plain_address(value: str) -> bool:
    if not _is_utf8(value):
        return False
    local, separator, domain = value.rpartition("@")
    if not separator or not _is_dot_atom(local):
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
    return _is_dot_atom(domain)


def _is_dot_atom(value: str) -> bool:
    return all(_EMAIL_ATOM.fullmatch(atom) for atom in value.split("."))


def _valid_external_id(value: str) -> bool:
    return bool(value.strip()) and _is_utf8(value) and len(value.encode()) <= 987


def _valid_message_id(value: str) -> bool:
    return bool(value) and value.strip() == value and _is_utf8(value) and len(value.encode()) <= 128


def _is_utf8(value: str) -> bool:
    return all(not 0xD800 <= ord(character) <= 0xDFFF for character in value)


def _document(body: bytes) -> Document:
    try:
        document: object = json.loads(body)
    except (UnicodeError, ValueError):
        return {}
    return document if isinstance(document, dict) else {}


def _field(document: Document, name: str) -> object:
    if name in document:
        return document[name]
    folded = name.casefold()
    return next((value for key, value in document.items() if key.casefold() == folded), None)


def _successful_document(body: bytes) -> Document:
    document = _document(body)
    if _field(document, "message") != "success":
        raise ValueError
    return document


def _decode_update(external_id: str, document: Document) -> UserWriteResult:
    errors = _field(document, "errors")
    if errors not in (None, []):
        raise ValueError
    return UserWriteResult(external_id)


def _decode_delete(external_id: str, document: Document) -> UserDeleteResult:
    deleted = _field(document, "deleted")
    if type(deleted) is not int or deleted not in (0, 1):
        raise ValueError
    return UserDeleteResult(external_id, deleted)


def _identities(document: Document, key: str) -> list[tuple[str, str, Document]]:
    entries = _field(document, key)
    if not isinstance(entries, list):
        raise ValueError
    selected = []
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError
        identifier, name = _field(item, "id"), _field(item, "name")
        if not isinstance(identifier, str) or not identifier or not isinstance(name, str) or not name:
            raise ValueError
        selected.append((identifier, name, item))
    return selected


def _campaigns(document: Document) -> CampaignsList:
    return CampaignsList(
        tuple(
            CampaignIdentity(identifier, name) for identifier, name, _ in _identities(document, "campaigns")
        )
    )


def _canvases(document: Document) -> CanvasesList:
    return CanvasesList(
        tuple(CanvasIdentity(identifier, name) for identifier, name, _ in _identities(document, "canvases"))
    )


def _segments(document: Document) -> SegmentsList:
    segments = []
    for identifier, name, item in _identities(document, "segments"):
        enabled = _field(item, "analytics_tracking_enabled")
        if enabled is not None and not isinstance(enabled, bool):
            raise ValueError
        segments.append(SegmentIdentity(identifier, name, bool(enabled)))
    return SegmentsList(tuple(segments))


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "braze", operation, message)


def _query_branch(
    operation: str, empty: Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _operation_failure(operation, kind, message))


def _mutation_branch(
    operation: str, empty: Output, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, empty, Receipt(), _operation_failure(operation, kind, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_operation_failure(operation, kind, message), delay)
