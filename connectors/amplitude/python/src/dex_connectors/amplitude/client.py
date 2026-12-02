# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated and bounded Amplitude API operations."""

from __future__ import annotations

import base64
import json
import math
import re
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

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

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    GET_ACTIVE_USER_COUNTS_DEFINITION,
    GET_USER_ACTIVITY_DEFINITION,
    IDENTIFY_USER_DEFINITION,
    QUERY_CHART_DEFINITION,
    SEARCH_USERS_DEFINITION,
    TRACK_EVENT_DEFINITION,
    UNSET_USER_PROPERTY_DEFINITION,
)
from .models import (
    ActiveUserCounts,
    ActiveUserCountsInput,
    ChartResult,
    GetUserActivityInput,
    IdentifiedUser,
    IdentifyUserInput,
    QueryChartInput,
    SearchUsersInput,
    TrackedEvent,
    TrackEventInput,
    UnsetUserPropertyInput,
    UserActivity,
    UserSearchPage,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amplitude", "searchUsers", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[UserSearchPage]:
    return QueryAttempt.branch_result(branch, UserSearchPage(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[UserSearchPage]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_user_search(user: object) -> bool:
    if not isinstance(user, str) or not user or user.strip() != user:
        return False
    try:
        byte_count = len(user.encode("utf-8"))
    except UnicodeEncodeError:
        return False
    return byte_count <= 256 and all(ord(character) >= 0x20 and ord(character) != 0x7F for character in user)


def _decode_users(body: bytes, user: str) -> UserSearchPage:
    raw: Any = json.loads(body)
    if (
        not isinstance(raw, dict)
        or not isinstance(raw.get("matches"), list)
        or not isinstance(raw.get("type"), str)
        or not raw["type"]
    ):
        raise ValueError("user search page is missing")
    user_ids: list[str] = []
    for match in raw["matches"]:
        if not isinstance(match, dict) or not isinstance(match.get("user_id"), str) or not match["user_id"]:
            raise ValueError("matched user ID is missing")
        user_ids.append(match["user_id"])
    return UserSearchPage(user, tuple(user_ids), raw["type"])


class Client:
    """Resolve project keys per call and send bounded Dashboard and ingestion requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Amplitude configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Amplitude request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.ingestion_url = {
            "https://amplitude.com": "https://api2.amplitude.com",
            "https://analytics.eu.amplitude.com": "https://api.eu.amplitude.com",
        }.get(self.base_url, self.base_url)
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def query_chart(self) -> QueryChartOperation:
        """Bind queryChart to this client."""
        return QueryChartOperation(self)

    def get_active_user_counts(self) -> GetActiveUserCountsOperation:
        """Bind getActiveUserCounts to this client."""
        return GetActiveUserCountsOperation(self)

    def get_user_activity(self) -> GetUserActivityOperation:
        """Bind getUserActivity to this client."""
        return GetUserActivityOperation(self)

    def unset_user_property(self) -> UnsetUserPropertyOperation:
        """Bind unsetUserProperty to this client."""
        return UnsetUserPropertyOperation(self)

    def track_event(self) -> TrackEventOperation:
        """Bind trackEvent to this client."""
        return TrackEventOperation(self)

    def identify_user(self) -> IdentifyUserOperation:
        """Bind identifyUser to this client."""
        return IdentifyUserOperation(self)

    def search_users(self) -> SearchUsersOperation:
        """Bind the searchUsers Query to this client."""
        return SearchUsersOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _resolve_keys(self, call: Call) -> tuple[str, str] | None:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
            secret_key = credential.secret_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return None
        return (api_key, secret_key) if api_key and secret_key else None

    async def _get(self, call: Call, path: str, parameters: dict[str, str]) -> _Exchange:
        keys = await self._resolve_keys(call)
        if keys is None:
            return _Exchange(error="credential")
        api_key, secret_key = keys
        if (
            not is_header_safe_credential(api_key)
            or not is_header_safe_credential(secret_key)
            or ":" in api_key
        ):
            return _Exchange(error="credential")
        authorization = base64.b64encode(f"{api_key}:{secret_key}".encode()).decode("ascii")
        query = urlencode(sorted(parameters.items()))
        exchange = await self._send(
            "GET", self.base_url + path + "?" + query, {"Authorization": "Basic " + authorization}
        )
        if api_key.encode() in exchange.body or secret_key.encode() in exchange.body:
            return _Exchange(exchange.status, retry_after=exchange.retry_after, error="credential_echo")
        return exchange

    async def _post(self, path: str, content_type: str, payload: bytes) -> _Exchange:
        return await self._send("POST", self.ingestion_url + path, {"Content-Type": content_type}, payload)

    async def _send(
        self, method: str, url: str, headers: dict[str, str], body: bytes | None = None
    ) -> _Exchange:
        try:
            request = self.http_client.build_request(
                method, url, headers={"Accept": "application/json", **headers}, content=body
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


class SearchUsersOperation:
    """Search project users by Amplitude or external identity."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query worker."""
        return SEARCH_USERS_DEFINITION

    async def invoke(self, call: Call, input: SearchUsersInput) -> QueryAttempt[UserSearchPage]:
        """Classify user search outcomes consistently with Go."""
        if not isinstance(input, SearchUsersInput) or not _valid_user_search(input.user):
            return _branch("defect", FailureKind.VALIDATION, "user must contain 1–256 printable characters")
        exchange = await self.client._get(call, "/api/2/usersearch", {"user": input.user})
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Amplitude credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Amplitude request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Amplitude rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Amplitude is temporarily unavailable", exchange.retry_after
            )
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Amplitude rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Amplitude response exceeded the configured limit",
            )
        if exchange.error == "credential_echo":
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Amplitude response contained credentials"
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Amplitude response was interrupted")
        try:
            page = _decode_users(exchange.body, input.user)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Amplitude returned invalid user-search JSON"
            )
        return QueryAttempt.branch_result("searched", page, Receipt())


class QueryChartOperation:
    """Read a saved Amplitude chart's data."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the saved chart Query definition."""
        return QUERY_CHART_DEFINITION

    async def invoke(self, call: Call, input: QueryChartInput) -> QueryAttempt[ChartResult]:
        """Return compact chart data or a classified Dashboard failure."""
        operation = "queryChart"
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", input.chart_id):
            return _query_branch(operation, ChartResult(), "defect", FailureKind.VALIDATION)
        exchange = await self.client._get(call, f"/api/3/chart/{input.chart_id}/query", {})
        failure = _dashboard_failure(operation, exchange, ChartResult(), has_missing=True)
        if failure is not None:
            return failure
        try:
            data = _chart_data(exchange.body)
        except (ValueError, RecursionError):
            return _query_branch(operation, ChartResult(), "invalidResponse", FailureKind.PROTOCOL)
        return QueryAttempt.branch_result("found", ChartResult(input.chart_id, data), Receipt())


class GetActiveUserCountsOperation:
    """Read active or new users grouped by a date interval."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the user counts Query definition."""
        return GET_ACTIVE_USER_COUNTS_DEFINITION

    async def invoke(self, call: Call, input: ActiveUserCountsInput) -> QueryAttempt[ActiveUserCounts]:
        """Validate the date range and return the provider count series."""
        operation = "getActiveUserCounts"
        metric = input.metric or "active"
        interval = input.interval_days or 1
        try:
            start = _parse_date(input.start_date, False)
            end = _parse_date(input.end_date, False)
        except ValueError:
            return _query_branch(operation, ActiveUserCounts(), "defect", FailureKind.VALIDATION)
        if (
            not 0 <= (end - start).days <= 366
            or metric not in ("active", "new")
            or interval not in (1, 7, 30)
        ):
            return _query_branch(operation, ActiveUserCounts(), "defect", FailureKind.VALIDATION)
        exchange = await self.client._get(
            call,
            "/api/2/users",
            {"start": input.start_date, "end": input.end_date, "m": metric, "i": str(interval)},
        )
        failure = _dashboard_failure(operation, exchange, ActiveUserCounts())
        if failure is not None:
            return failure
        try:
            dates, series = _count_series(exchange.body)
        except (ValueError, OverflowError, RecursionError):
            return _query_branch(operation, ActiveUserCounts(), "invalidResponse", FailureKind.PROTOCOL)
        value = ActiveUserCounts(input.start_date, input.end_date, metric, interval, dates, series)
        return QueryAttempt.branch_result("counted", value, Receipt())


class GetUserActivityOperation:
    """Read bounded activity counts and event names for an Amplitude user."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the user activity Query definition."""
        return GET_USER_ACTIVITY_DEFINITION

    async def invoke(self, call: Call, input: GetUserActivityInput) -> QueryAttempt[UserActivity]:
        """Validate the page selection and return an activity summary."""
        operation = "getUserActivity"
        limit = input.limit or 100
        direction = input.direction or "latest"
        digits = input.amplitude_id.lstrip("0")
        if (
            not re.fullmatch(r"[0-9]+", input.amplitude_id)
            or not digits
            or len(digits) > 20
            or int(digits) > 2**64 - 1
            or not 1 <= limit <= 1000
            or not 0 <= input.offset <= 1_000_000
            or direction not in ("latest", "earliest")
        ):
            return _query_branch(operation, UserActivity(), "defect", FailureKind.VALIDATION)
        exchange = await self.client._get(
            call,
            "/api/2/useractivity",
            {
                "user": input.amplitude_id,
                "offset": str(input.offset),
                "limit": str(limit),
                "direction": direction,
            },
        )
        failure = _dashboard_failure(operation, exchange, UserActivity(), has_missing=True)
        if failure is not None:
            return failure
        try:
            activity = _user_activity(exchange.body, input.amplitude_id)
        except (ValueError, RecursionError):
            return _query_branch(operation, UserActivity(), "invalidResponse", FailureKind.PROTOCOL)
        return QueryAttempt.branch_result("found", activity, Receipt())


class TrackEventOperation:
    """Upload analytics events with a stable provider insert ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the event upload Mutation definition."""
        return TRACK_EVENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: TrackEventInput) -> IdempotencyKey:
        """Use the Dex call ID as the provider's deduplication key."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: TrackEventInput) -> MutationAttempt[TrackedEvent]:
        """Upload one event and preserve the insert ID on retry."""
        operation = "trackEvent"
        zero = TrackedEvent()
        properties = input.event_properties or {}
        if (
            not _valid_user_search(input.user_id)
            or len(input.user_id.encode()) < 5
            or not _valid_user_search(input.event_type)
            or any(
                not _valid_user_search(name) or not _valid_property_value(value)
                for name, value in properties.items()
            )
        ):
            return _mutation_branch(operation, zero, "defect", FailureKind.VALIDATION)
        api_key = await _ingestion_key(self.client, call)
        if api_key is None:
            return _ingestion_auth_failure(operation, zero, call)
        insert_id = str(call.idempotency_key)
        event: dict[str, object] = {
            "user_id": input.user_id,
            "event_type": input.event_type,
            "insert_id": insert_id,
        }
        if properties:
            event["event_properties"] = dict(sorted(properties.items()))
        payload = _encode_provider_json({"api_key": api_key, "events": [event]}).encode()
        if len(payload) > 1024 * 1024:
            return _mutation_branch(operation, zero, "defect", FailureKind.VALIDATION)
        exchange = await self.client._post("/2/httpapi", "application/json", payload)
        failure = _ingestion_failure(operation, zero, call, exchange)
        if failure is not None:
            return failure
        response = _ingestion_body(exchange.body)
        if (
            response is None
            or _provider_int(response.get("code")) != 200
            or _provider_int(response.get("events_ingested")) != 1
        ):
            return MutationAttempt.retry(_operation_failure(operation, FailureKind.PROTOCOL))
        value = TrackedEvent(input.user_id, input.event_type, insert_id)
        return MutationAttempt.branch_result("tracked", value, _receipt(call, insert_id))


class IdentifyUserOperation:
    """Absolutely replace an Amplitude user property with a string value."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the property replacement Mutation definition."""
        return IDENTIFY_USER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: IdentifyUserInput) -> IdempotencyKey:
        """Use the Dex call ID to identify retries of the replacement."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: IdentifyUserInput) -> MutationAttempt[IdentifiedUser]:
        """Set the named property, including to an empty string."""
        return await _update_property(
            self.client,
            call,
            "identifyUser",
            input.user_id,
            input.property_name,
            "$set",
            input.property_value,
        )


class UnsetUserPropertyOperation:
    """Remove an Amplitude user property from future events."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the property removal Mutation definition."""
        return UNSET_USER_PROPERTY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UnsetUserPropertyInput) -> IdempotencyKey:
        """Use the Dex call ID to identify retries of the removal."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UnsetUserPropertyInput) -> MutationAttempt[IdentifiedUser]:
        """Remove the named property through the Identify API."""
        return await _update_property(
            self.client, call, "unsetUserProperty", input.user_id, input.property_name, "$unset", "-"
        )


_Value = TypeVar("_Value")


def _operation_failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "amplitude", operation, f"Amplitude {operation} failed: {kind.value}")


def _query_branch(operation: str, zero: _Value, branch: str, kind: FailureKind) -> QueryAttempt[_Value]:
    return QueryAttempt.branch_result(branch, zero, Receipt(), _operation_failure(operation, kind))


def _dashboard_failure(
    operation: str, exchange: _Exchange, zero: _Value, *, has_missing: bool = False
) -> QueryAttempt[_Value] | None:
    if exchange.error == "credential":
        return _query_branch(operation, zero, "defect", FailureKind.AUTHENTICATION)
    if exchange.error == "request":
        return QueryAttempt.retry(_operation_failure(operation, FailureKind.TRANSPORT))
    if exchange.status == 429:
        return QueryAttempt.retry(_operation_failure(operation, FailureKind.RATE_LIMIT), exchange.retry_after)
    if exchange.status == 408 or exchange.status >= 500:
        return QueryAttempt.retry(
            _operation_failure(operation, FailureKind.AVAILABILITY), exchange.retry_after
        )
    if exchange.status == 404 and has_missing:
        return QueryAttempt.branch_result("missing", zero, Receipt())
    if exchange.status != 200:
        return _query_branch(operation, zero, "providerRejected", FailureKind.PROVIDER_REJECTION)
    if exchange.error == "too_large":
        return _query_branch(operation, zero, "invalidResponse", FailureKind.RESPONSE_TOO_LARGE)
    if exchange.error == "credential_echo":
        return _query_branch(operation, zero, "invalidResponse", FailureKind.PROTOCOL)
    if exchange.error:
        return QueryAttempt.retry(_operation_failure(operation, FailureKind.TRANSPORT))
    return None


_JSON_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[^" \t\r\n]+')


def _chart_data(body: bytes) -> str:
    # Preserve provider number and escape spellings, as Go's json.Compact does.
    text = body.decode()
    document = _decode_object(body)
    if not isinstance(document.get("data"), (dict, list)):
        raise ValueError("chart data object or array is required")
    decoder = json.JSONDecoder()
    position = _skip_json_space(text, 0) + 1
    data = ""
    while True:
        key, key_end = decoder.raw_decode(text, _skip_json_space(text, position))
        value_start = _skip_json_space(text, _skip_json_space(text, key_end) + 1)
        _, value_end = decoder.raw_decode(text, value_start)
        if key == "data":
            data = "".join(_JSON_TOKEN.findall(text[value_start:value_end]))
        position = _skip_json_space(text, value_end)
        if text[position] == "}":
            return data
        position += 1


def _skip_json_space(text: str, position: int) -> int:
    while position < len(text) and text[position] in " \t\r\n":
        position += 1
    return position


def _parse_date(value: str, separated: bool) -> date:
    pattern = r"[0-9]{4}-[0-9]{2}-[0-9]{2}" if separated else r"[0-9]{8}"
    if not re.fullmatch(pattern, value):
        raise ValueError("invalid Amplitude date")
    return date.fromisoformat(value)


def _reject_json_constant(constant: str) -> Any:
    raise ValueError("invalid JSON number")


def _decode_object(body: bytes) -> dict[str, Any]:
    value = json.loads(body.decode(), parse_constant=_reject_json_constant)
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    return value


def _count_series(body: bytes) -> tuple[tuple[str, ...], tuple[tuple[float, ...], ...]]:
    document = _decode_object(body).get("data")
    if not isinstance(document, dict):
        raise ValueError("missing count data")
    dates = document.get("xValues")
    series = document.get("series")
    if not isinstance(dates, list) or len(dates) > 366 or not isinstance(series, list) or len(series) > 100:
        raise ValueError("invalid count series")
    for value in dates:
        if not isinstance(value, str):
            raise ValueError("invalid count date")
        _parse_date(value, True)
    counts: list[tuple[float, ...]] = []
    for row in series:
        values = [] if row is None else row
        if not isinstance(values, list) or len(values) != len(dates):
            raise ValueError("mismatched count series")
        if any(
            value is not None and (type(value) not in (int, float) or not math.isfinite(value))
            for value in values
        ):
            raise ValueError("invalid count")
        counts.append(tuple(float(value) if value is not None else 0.0 for value in values))
    return tuple(dates), tuple(counts)


def _provider_int(value: object) -> int | None:
    if value is None:
        return 0
    return value if type(value) is int and -(2**63) <= value < 2**63 else None


def _user_activity(body: bytes, amplitude_id: str) -> UserActivity:
    document = _decode_object(body)
    details, events = document.get("userData"), document.get("events")
    if not isinstance(details, dict) or not isinstance(events, list) or len(events) > 5000:
        raise ValueError("invalid activity page")
    user_id = details.get("user_id")
    event_count = _provider_int(details.get("num_events"))
    session_count = _provider_int(details.get("num_sessions"))
    if (
        (user_id is not None and not isinstance(user_id, str))
        or event_count is None
        or event_count < 0
        or session_count is None
        or session_count < 0
    ):
        raise ValueError("invalid activity totals")
    event_types: list[str] = []
    for event in events:
        event_type = event.get("event_type") if isinstance(event, dict) else None
        if not isinstance(event_type, str) or not event_type or len(event_type.encode()) > 1024:
            raise ValueError("invalid activity event type")
        event_types.append(event_type)
    return UserActivity(
        amplitude_id, user_id or "", event_count, session_count, len(events), tuple(event_types)
    )


async def _update_property(
    client: Client, call: Call, operation: str, user_id: str, name: str, action: str, value: str
) -> MutationAttempt[IdentifiedUser]:
    zero = IdentifiedUser()
    if not _valid_user_search(user_id) or not _valid_user_search(name) or not _valid_property_value(value):
        return _mutation_branch(operation, zero, "defect", FailureKind.VALIDATION)
    api_key = await _ingestion_key(client, call)
    if api_key is None:
        return _ingestion_auth_failure(operation, zero, call)
    identification = _encode_provider_json({"user_id": user_id, "user_properties": {action: {name: value}}})
    form = urlencode({"api_key": api_key, "identification": identification})
    exchange = await client._post("/identify", "application/x-www-form-urlencoded", form.encode())
    failure = _ingestion_failure(operation, zero, call, exchange)
    if failure is not None:
        return failure
    if exchange.body:
        response = _ingestion_body(exchange.body)
        if (
            response is None
            or _provider_int(response.get("code")) != 200
            or response.get("error") not in (None, "")
        ):
            return MutationAttempt.retry(_operation_failure(operation, FailureKind.PROTOCOL))
    branch = "identified" if action == "$set" else "unset"
    return MutationAttempt.branch_result(branch, IdentifiedUser(user_id, name), _receipt(call, user_id))


async def _ingestion_key(client: Client, call: Call) -> str | None:
    keys = await client._resolve_keys(call)
    return keys[0] if keys and is_header_safe_credential(keys[0]) else None


def _ingestion_auth_failure(operation: str, zero: _Value, call: Call) -> MutationAttempt[_Value]:
    if call.context is not None and call.context.attempt > 1:
        return MutationAttempt.retry(_operation_failure(operation, FailureKind.AUTHENTICATION))
    return _mutation_branch(operation, zero, "defect", FailureKind.AUTHENTICATION)


def _ingestion_failure(
    operation: str, zero: _Value, call: Call, exchange: _Exchange
) -> MutationAttempt[_Value] | None:
    if exchange.error:
        return MutationAttempt.retry(
            _operation_failure(operation, FailureKind.TRANSPORT), exchange.retry_after
        )
    if exchange.status == 429:
        return MutationAttempt.retry(
            _operation_failure(operation, FailureKind.RATE_LIMIT), exchange.retry_after
        )
    if exchange.status == 408 or exchange.status >= 500:
        return MutationAttempt.retry(
            _operation_failure(operation, FailureKind.AVAILABILITY), exchange.retry_after
        )
    if exchange.status == 200:
        return None
    if (call.context is None or call.context.attempt <= 1) and exchange.status in (
        400,
        401,
        403,
        404,
        411,
        413,
        414,
        415,
        422,
    ):
        response = _ingestion_body(exchange.body)
        if (
            response is not None
            and isinstance(response.get("error"), str)
            and response["error"]
            and _provider_int(response.get("code")) == 0
            and _provider_int(response.get("events_ingested")) == 0
        ):
            return _mutation_branch(operation, zero, "providerRejected", FailureKind.PROVIDER_REJECTION)
    return MutationAttempt.retry(_operation_failure(operation, FailureKind.TRANSPORT))


def _mutation_branch(operation: str, zero: _Value, branch: str, kind: FailureKind) -> MutationAttempt[_Value]:
    return MutationAttempt.branch_result(branch, zero, Receipt(), _operation_failure(operation, kind))


def _receipt(call: Call, provider_object_id: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="amplitude",
        provider_object_id=provider_object_id,
    )


def _valid_property_value(value: str) -> bool:
    try:
        return len(value.encode()) <= 8192
    except UnicodeEncodeError:
        return False


def _encode_provider_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).translate(
        {ord(character): f"\\u{ord(character):04x}" for character in "<>&\u2028\u2029"}
    )


def _ingestion_body(body: bytes) -> dict[str, Any] | None:
    try:
        return _decode_object(body)
    except (ValueError, RecursionError):
        return None
