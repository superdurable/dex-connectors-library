# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""PostHog capture and insight operations with Go-compatible provider decisions."""

import hashlib
import json
import re
from datetime import UTC, datetime
from typing import Any, Generic, TypeVar
from urllib.parse import urlsplit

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
from dex_connectors.sdk.projectconfig.broker import (
    ConnectionNotSelectedError,
    CredentialBrokerRejectedError,
)
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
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

from ._generated.config import Config as _GeneratedConfig
from ._generated.config import Credentials as _GeneratedCredentials
from ._generated.definitions import ACCEPTED as ACCEPTED
from ._generated.definitions import CAPTURE_EVENT_DEFINITION as CAPTURE_EVENT_DEFINITION
from ._generated.definitions import CAPTURE_EVENT_OPERATION_ID as CAPTURE_EVENT_OPERATION_ID
from ._generated.definitions import CONNECTOR_ID as CONNECTOR_ID
from ._generated.definitions import (
    CREATE_ALIAS_DEFINITION,
    IDENTIFY_PERSON_DEFINITION,
    TRACK_PAGE_VIEW_DEFINITION,
    TRACK_SCREEN_VIEW_DEFINITION,
)
from ._generated.definitions import DEFECT as DEFECT
from ._generated.definitions import INVALID_RESPONSE as INVALID_RESPONSE
from ._generated.definitions import LIST_INSIGHTS_DEFINITION as LIST_INSIGHTS_DEFINITION
from ._generated.definitions import LIST_INSIGHTS_OPERATION_ID as LIST_INSIGHTS_OPERATION_ID
from ._generated.definitions import LISTED as LISTED
from ._generated.definitions import PROVIDER_REJECTED as PROVIDER_REJECTED
from ._generated.definitions import QUOTA_LIMITED as QUOTA_LIMITED
from .models import (
    CapturedEvent,
    CaptureEventInput,
    CreateAliasInput,
    IdentifyPersonInput,
    InsightMetadata,
    InsightsPage,
    ListInsightsInput,
    TrackPageViewInput,
    TrackScreenViewInput,
)


class Config(_GeneratedConfig):
    """PostHog public and private API endpoints and HTTP response limits."""

    __slots__ = ()


class Credentials(_GeneratedCredentials):
    """Secret project and personal keys, resolved afresh for each provider attempt."""

    __slots__ = ()


class Client:
    """Own a redirect-safe provider client and immutable PostHog settings."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("PostHog configuration and credential source are required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("PostHog timeout and response limit must be positive")
        self.capture_url = validate_base_url(config.capture_url or "https://us.i.posthog.com")
        self.app_url = validate_base_url(config.app_url or "https://us.posthog.com")
        self.max_response_bytes = config.max_response_bytes or 2_097_152
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds or 15)

    def capture_event(self) -> "CaptureEventOperation":
        """Bind the deduplicated event Mutation to this provider client."""
        return CaptureEventOperation(self)

    def list_insights(self) -> "ListInsightsOperation":
        """Bind the saved insight Query to this provider client."""
        return ListInsightsOperation(self)

    def create_alias(self) -> "CreateAliasOperation":
        """Bind the createAlias Mutation to this provider client."""
        return CreateAliasOperation(self)

    def identify_person(self) -> "IdentifyPersonOperation":
        """Bind the identifyPerson Mutation to this provider client."""
        return IdentifyPersonOperation(self)

    def track_page_view(self) -> "TrackPageViewOperation":
        """Bind the trackPageView Mutation to this provider client."""
        return TrackPageViewOperation(self)

    def track_screen_view(self) -> "TrackScreenViewOperation":
        """Bind the trackScreenView Mutation to this provider client."""
        return TrackScreenViewOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def request(
        self, method: str, address: str, headers: dict[str, str], body: bytes | None
    ) -> httpx.Response | None:
        """Send one provider request; a missing response means a transport failure."""
        request = self.http_client.build_request(method, address, headers=headers, content=body)
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return None
        return response


CaptureInput = TypeVar("CaptureInput")


class _CaptureOperation(Generic[CaptureInput]):
    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("PostHog client is required")
        self.client = client

    def idempotency_key(self, call_id: CallID, input: CaptureInput) -> IdempotencyKey:
        """Derive PostHog's stable UUID from the SHA-256 of Dex's call ID."""
        part = hashlib.sha256(str(call_id).encode()).hexdigest()[:32]
        return IdempotencyKey(f"{part[:8]}-{part[8:12]}-{part[12:16]}-{part[16:20]}-{part[20:]}")


class CaptureEventOperation(_CaptureOperation[CaptureEventInput]):
    """Send one event with a UUID derived from the stable Dex call identity."""

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return CAPTURE_EVENT_DEFINITION

    async def invoke(self, call: Call, input: CaptureEventInput) -> MutationAttempt[CapturedEvent]:
        """Validate a stable event and send one provider attempt."""
        if not isinstance(input, CaptureEventInput) or not _valid_text(input.event, 256):
            return _capture_failure(
                CAPTURE_EVENT_OPERATION_ID, DEFECT, FailureKind.VALIDATION, "event is invalid"
            )
        if not _valid_properties(input.properties):
            return _capture_failure(
                CAPTURE_EVENT_OPERATION_ID, DEFECT, FailureKind.VALIDATION, "event properties are invalid"
            )
        return await _capture(
            self.client,
            call,
            CAPTURE_EVENT_OPERATION_ID,
            input.event,
            input.distinct_id,
            input.timestamp,
            input.properties,
        )


class CreateAliasOperation(_CaptureOperation[CreateAliasInput]):
    """Send the PostHog createAlias event with a stable UUID."""

    def definition(self) -> MutationDefinition:
        """Return the manifest contract."""
        return CREATE_ALIAS_DEFINITION

    async def invoke(self, call: Call, input: CreateAliasInput) -> MutationAttempt[CapturedEvent]:
        """Validate the operation input and send one provider attempt."""
        if not _valid_text(input.alias, 512) or input.alias == input.distinct_id:
            return _capture_failure(
                "createAlias", DEFECT, FailureKind.VALIDATION, "alias is invalid or equals the distinct ID"
            )
        return await _capture(
            self.client,
            call,
            "createAlias",
            "$create_alias",
            input.distinct_id,
            input.timestamp,
            {"alias": input.alias},
        )


class IdentifyPersonOperation(_CaptureOperation[IdentifyPersonInput]):
    """Send the PostHog identifyPerson event with a stable UUID."""

    def definition(self) -> MutationDefinition:
        """Return the manifest contract."""
        return IDENTIFY_PERSON_DEFINITION

    async def invoke(self, call: Call, input: IdentifyPersonInput) -> MutationAttempt[CapturedEvent]:
        """Validate the operation input and send one provider attempt."""
        if not input.properties or len(input.properties) > 100 or not _valid_properties(input.properties):
            return _capture_failure(
                "identifyPerson", DEFECT, FailureKind.VALIDATION, "person properties are empty or invalid"
            )
        return await _capture(
            self.client,
            call,
            "identifyPerson",
            "$identify",
            input.distinct_id,
            input.timestamp,
            {"$set": input.properties},
        )


class TrackPageViewOperation(_CaptureOperation[TrackPageViewInput]):
    """Send the PostHog trackPageView event with a stable UUID."""

    def definition(self) -> MutationDefinition:
        """Return the manifest contract."""
        return TRACK_PAGE_VIEW_DEFINITION

    async def invoke(self, call: Call, input: TrackPageViewInput) -> MutationAttempt[CapturedEvent]:
        """Validate the operation input and send one provider attempt."""
        if not _valid_page_url(input.url):
            return _capture_failure(
                "trackPageView",
                DEFECT,
                FailureKind.VALIDATION,
                "page URL must be HTTPS without credentials, query, or fragment",
            )
        return await _capture(
            self.client,
            call,
            "trackPageView",
            "$pageview",
            input.distinct_id,
            input.timestamp,
            {"$current_url": input.url},
        )


class TrackScreenViewOperation(_CaptureOperation[TrackScreenViewInput]):
    """Send the PostHog trackScreenView event with a stable UUID."""

    def definition(self) -> MutationDefinition:
        """Return the manifest contract."""
        return TRACK_SCREEN_VIEW_DEFINITION

    async def invoke(self, call: Call, input: TrackScreenViewInput) -> MutationAttempt[CapturedEvent]:
        """Validate the operation input and send one provider attempt."""
        if not _valid_text(input.name, 256):
            return _capture_failure(
                "trackScreenView", DEFECT, FailureKind.VALIDATION, "screen name is invalid"
            )
        return await _capture(
            self.client,
            call,
            "trackScreenView",
            "$screen",
            input.distinct_id,
            input.timestamp,
            {"$screen_name": input.name},
        )


class ListInsightsOperation:
    """Read one bounded page of saved insight identities without private metadata."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("PostHog client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_INSIGHTS_DEFINITION

    async def invoke(self, call: Call, input: ListInsightsInput) -> QueryAttempt[InsightsPage]:
        """Validate the page request and classify a single provider response."""
        if (
            not isinstance(input, ListInsightsInput)
            or type(input.project_id) is not int
            or input.project_id <= 0
            or type(input.offset) is not int
            or input.offset < 0
            or type(input.limit) is not int
            or not 0 <= input.limit <= 100
        ):
            return _insights_failure(
                DEFECT, FailureKind.VALIDATION, "project ID, offset, or limit is invalid"
            )
        limit = input.limit or 20
        try:
            credentials = await self.client.credentials.resolve(call)
        except Exception as error:
            if not _is_terminal_credential_error(error):
                return _insights_retry(
                    FailureKind.AVAILABILITY, "PostHog personal API key is temporarily unavailable"
                )
            credentials = None
        try:
            key = "" if credentials is None else credentials.personal_api_key.reveal()
        except AttributeError:
            key = ""
        if not key or not is_header_safe_credential(key):
            return _insights_failure(
                DEFECT, FailureKind.AUTHENTICATION, "PostHog personal API key is unavailable or invalid"
            )
        address = (
            f"{self.client.app_url}/api/projects/{input.project_id}/insights/"
            f"?limit={limit}&offset={input.offset}"
        )
        response = await self.client.request(
            "GET", address, {"Accept": "application/json", "Authorization": "Bearer " + key}, None
        )
        if response is None:
            return _insights_retry(FailureKind.TRANSPORT, "PostHog insight response is unavailable")
        try:
            status = response.status_code
            after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return _insights_retry(FailureKind.RATE_LIMIT, "PostHog rate limited insight listing", after)
            if status == 408 or status >= 500:
                return _insights_retry(
                    FailureKind.AVAILABILITY, "PostHog insight listing is temporarily unavailable", after
                )
            if status != 200:
                return _insights_failure(
                    PROVIDER_REJECTED,
                    _rejection_kind(status),
                    f"PostHog rejected insight listing with HTTP {status}",
                )
            try:
                answer = json.loads(await read_bounded_body(response, self.client.max_response_bytes))
            except BodyTooLargeError:
                return _insights_failure(
                    INVALID_RESPONSE,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "PostHog insight page exceeded the limit",
                )
            except ProviderTransportError:
                return _insights_retry(FailureKind.TRANSPORT, "PostHog insight response was interrupted")
            except (ValueError, UnicodeDecodeError):
                return _insights_failure(
                    INVALID_RESPONSE, FailureKind.PROTOCOL, "PostHog returned an invalid insight page"
                )
            try:
                page = _decode_insights_page(answer, input.offset, limit)
            except (ValueError, TypeError):
                return _insights_failure(
                    INVALID_RESPONSE, FailureKind.PROTOCOL, "PostHog returned an invalid insight page"
                )
            return QueryAttempt.branch_result(LISTED, page, Receipt())
        finally:
            await response.aclose()


async def _capture(
    client: Client,
    call: Call,
    operation: str,
    event: str,
    distinct_id: str,
    timestamp: str,
    properties: dict[str, Any],
) -> MutationAttempt[CapturedEvent]:
    if not _valid_text(distinct_id, 512) or len(str(call.idempotency_key or "")) != 36:
        return _capture_failure(
            operation, DEFECT, FailureKind.VALIDATION, "distinct ID or stable call identity is invalid"
        )
    timestamp_text = _canonical_timestamp(timestamp)
    if timestamp_text is None:
        return _capture_failure(
            operation, DEFECT, FailureKind.VALIDATION, "timestamp must be an RFC3339 instant"
        )
    try:
        credentials = await client.credentials.resolve(call)
    except Exception as error:
        if operation == CAPTURE_EVENT_OPERATION_ID and not _is_terminal_credential_error(error):
            return _capture_retry(
                operation, FailureKind.AVAILABILITY, "PostHog project token is temporarily unavailable"
            )
        credentials = None
    try:
        token = "" if credentials is None else credentials.project_token.reveal()
    except AttributeError:
        token = ""
    if not token or not is_header_safe_credential(token):
        return _capture_failure(
            operation, DEFECT, FailureKind.AUTHENTICATION, "PostHog project token is unavailable or invalid"
        )
    payload: dict[str, Any] = {
        "token": token,
        "event": event,
        "distinct_id": distinct_id,
        "timestamp": timestamp_text,
        "uuid": str(call.idempotency_key),
    }
    if properties:
        payload["properties"] = properties
    document = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    for character in "<>&\u2028\u2029":
        document = document.replace(character, f"\\u{ord(character):04x}")
    body = document.encode()
    if len(body) > 1 << 20:
        return _capture_failure(operation, DEFECT, FailureKind.VALIDATION, "event payload exceeds the limit")
    response = await client.request(
        "POST",
        client.capture_url + "/i/v0/e/",
        {"Accept": "application/json", "Content-Type": "application/json"},
        body,
    )
    if response is None:
        return _capture_retry(operation, FailureKind.TRANSPORT, "PostHog capture response is unavailable")
    try:
        status = response.status_code
        after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
        if status == 429:
            return _capture_retry(operation, FailureKind.RATE_LIMIT, "PostHog rate limited capture", after)
        if status == 408 or status >= 500:
            return _capture_retry(
                operation, FailureKind.AVAILABILITY, "PostHog capture is temporarily unavailable", after
            )
        if status != 200:
            if status in _DEFINITE_REFUSAL_STATUSES and (
                operation == CAPTURE_EVENT_OPERATION_ID
                or await _has_refusal_evidence(response, client.max_response_bytes)
            ):
                return _capture_failure(
                    operation,
                    PROVIDER_REJECTED,
                    _rejection_kind(status),
                    f"PostHog rejected capture with HTTP {status}",
                )
            return _capture_retry(
                operation,
                FailureKind.AVAILABILITY,
                f"PostHog capture outcome is unknown after HTTP {status}",
                after,
            )
        try:
            answer = json.loads(await read_bounded_body(response, client.max_response_bytes))
        except BodyTooLargeError:
            return _capture_retry(
                operation, FailureKind.RESPONSE_TOO_LARGE, "PostHog capture confirmation exceeded the limit"
            )
        except ProviderTransportError:
            return _capture_retry(
                operation, FailureKind.TRANSPORT, "PostHog capture confirmation was interrupted"
            )
        except (ValueError, UnicodeDecodeError):
            return _capture_retry(operation, FailureKind.PROTOCOL, "PostHog capture confirmation is unusable")
        if not isinstance(answer, dict) or answer.get("status") != "Ok":
            return _capture_retry(operation, FailureKind.PROTOCOL, "PostHog capture confirmation is unusable")
        if answer.get("quota_limited") not in (None, [], {}):
            return _capture_failure(
                operation,
                QUOTA_LIMITED,
                FailureKind.PROVIDER_REJECTION,
                "PostHog reported an event quota limit",
            )
        return MutationAttempt.branch_result(
            ACCEPTED, CapturedEvent(str(call.idempotency_key), True), Receipt()
        )
    finally:
        await response.aclose()


async def _has_refusal_evidence(response: httpx.Response, maximum_bytes: int) -> bool:
    try:
        document = json.loads(await read_bounded_body(response, maximum_bytes))
    except (BodyTooLargeError, ProviderTransportError, ValueError):
        return False
    if not isinstance(document, dict):
        return False
    fields = [document.get(field) for field in ("error", "detail", "message")]
    return all(value is None or isinstance(value, str) for value in fields) and any(
        isinstance(value, str) and value.strip() for value in fields
    )


def _utf8_length(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return 1 << 21


def _valid_text(value: object, limit: int) -> bool:
    return isinstance(value, str) and bool(value.strip()) and _utf8_length(value) <= limit


def _valid_properties(value: object) -> bool:
    return isinstance(value, dict) and all(
        _valid_text(name, 128)
        and not name.startswith("$")
        and name.lower() not in {"token", "api_key", "password", "secret"}
        and isinstance(item, str)
        and _utf8_length(item) <= 4096
        for name, item in value.items()
    )


def _valid_page_url(value: object) -> bool:
    if (
        not isinstance(value, str)
        or _utf8_length(value) > 2048
        or any(ord(c) < 32 or ord(c) == 127 for c in value)
    ):
        return False
    try:
        url = urlsplit(value)
        return (
            url.scheme == "https"
            and bool(url.hostname)
            and url.username is None
            and not url.query
            and not url.fragment
        )
    except ValueError:
        return False


def _canonical_timestamp(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:[.,](\d+))?(Z|[+-]\d\d:\d\d)", value)
    if match is None:
        return None
    try:
        second = datetime.fromisoformat(match[1] + match[3]).astimezone(UTC)
    except (ValueError, OverflowError):
        return None
    fraction = (match[2] or "")[:9].rstrip("0")
    if not fraction and second == datetime.min.replace(tzinfo=UTC):
        return None
    return second.isoformat()[:-6] + (f".{fraction}" if fraction else "") + "Z"


def _decode_insights_page(answer: Any, offset: int, limit: int) -> InsightsPage:
    if not isinstance(answer, dict) or not isinstance(answer.get("results"), list):
        raise ValueError("missing insight results")
    results = answer["results"]
    if len(results) > limit or not isinstance(answer.get("next"), (str, type(None))):
        raise ValueError("invalid insight page")
    insights: list[InsightMetadata] = []
    for item in results:
        if (
            not isinstance(item, dict)
            or type(item.get("id")) is not int
            or item["id"] <= 0
            or not isinstance(item.get("name"), (str, type(None)))
        ):
            raise ValueError("invalid insight metadata")
        insights.append(InsightMetadata(item["id"], item.get("name") or ""))
    return InsightsPage(tuple(insights), bool(answer.get("next")), offset, limit)


_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


def _is_terminal_credential_error(error: BaseException) -> bool:
    """Report a resolve failure no later attempt clears; every other resolve error is transient."""
    # Imported here because the generated connection module imports this client.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def _rejection_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _capture_failure(
    operation: str, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[CapturedEvent]:
    return MutationAttempt.branch_result(
        branch, CapturedEvent(), Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _capture_retry(
    operation: str, kind: FailureKind, message: str, after: float = 0
) -> MutationAttempt[CapturedEvent]:
    return MutationAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after)


def _insights_failure(branch: str, kind: FailureKind, message: str) -> QueryAttempt[InsightsPage]:
    return QueryAttempt.branch_result(
        branch, InsightsPage(), Receipt(), Failure(kind, CONNECTOR_ID, LIST_INSIGHTS_OPERATION_ID, message)
    )


def _insights_retry(kind: FailureKind, message: str, after: float = 0) -> QueryAttempt[InsightsPage]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, LIST_INSIGHTS_OPERATION_ID, message), after)
