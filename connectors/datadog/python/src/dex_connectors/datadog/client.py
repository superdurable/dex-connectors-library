# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Datadog provider reads and Go-compatible branch classification."""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from functools import partial
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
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
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.providerhttp import (
    MAX_ERROR_BODY_BYTES,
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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    CREATE_MONITOR_DEFINITION,
    DELETE_MONITOR_DEFINITION,
    GET_MONITOR_DEFINITION,
    UPDATE_MONITOR_DEFINITION,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_MONITORS_DEFINITION as LIST_MONITORS_DEFINITION,
)
from ._generated.definitions import (
    LIST_MONITORS_OPERATION_ID as LIST_MONITORS_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    QUERIED as QUERIED,
)
from ._generated.definitions import (
    QUERY_METRICS_DEFINITION as QUERY_METRICS_DEFINITION,
)
from ._generated.definitions import (
    QUERY_METRICS_OPERATION_ID as QUERY_METRICS_OPERATION_ID,
)
from .models import (
    CreateMonitorInput,
    DeletedMonitor,
    DeleteMonitorInput,
    GetMonitorInput,
    ListMonitorsInput,
    MetricSeries,
    MetricsQuery,
    Monitor,
    MonitorsPage,
    QueryMetricsInput,
    UpdateMonitorInput,
)

PROVIDER_NAME = "Datadog"
_DEFAULT_BASE_URL = "https://api.datadoghq.com"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_STATUS_KINDS = {
    401: FailureKind.AUTHENTICATION,
    403: FailureKind.AUTHORIZATION,
    404: FailureKind.NOT_FOUND,
    400: FailureKind.VALIDATION,
    422: FailureKind.VALIDATION,
}

Output = TypeVar("Output")


class _InexactPointNumberError(ValueError):
    """A provider point number cannot be preserved in the Dex output."""


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Datadog configuration is required")
        if credentials is None:
            raise ValueError("Datadog credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Datadog timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def query_metrics(self) -> QueryMetricsOperation:
        """Bind the metric query Query to this client."""
        return QueryMetricsOperation(self)

    def list_monitors(self) -> ListMonitorsOperation:
        """Bind the monitor page Query to this client."""
        return ListMonitorsOperation(self)

    def get_monitor(self) -> GetMonitorOperation:
        """Bind the monitor lookup Query."""
        return GetMonitorOperation(self)

    def create_monitor(self) -> CreateMonitorOperation:
        """Bind the fenced monitor creation Mutation."""
        return CreateMonitorOperation(self)

    def update_monitor(self) -> UpdateMonitorOperation:
        """Bind the absolute monitor update Mutation."""
        return UpdateMonitorOperation(self)

    def delete_monitor(self) -> DeleteMonitorOperation:
        """Bind the monitor deletion Mutation."""
        return DeleteMonitorOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def execute_query(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        success: str,
        decode: Callable[[Any], Output],
        not_found: str = PROVIDER_REJECTED,
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go executeQuery helper."""
        headers = await self._credential_headers(call, operation)
        if isinstance(headers, Failure):
            return QueryAttempt.branch_result(DEFECT, empty, Receipt(), headers)
        try:
            request = self.http_client.build_request("GET", self.base_url + path, headers=headers)
        except (httpx.HTTPError, ValueError):
            return _failed(operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "request could not be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, f"{PROVIDER_NAME} request failed", 0)
        try:
            status = response.status_code
            if status in (408, 409, 429) or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                return _retry(operation, kind, f"{PROVIDER_NAME} returned HTTP {status}", retry_after)
            if status != 200:
                kind = _STATUS_KINDS.get(status, FailureKind.PROVIDER_REJECTION)
                return _failed(
                    operation,
                    not_found if status == 404 else PROVIDER_REJECTED,
                    empty,
                    kind,
                    f"{PROVIDER_NAME} returned HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "response was interrupted", 0)
            try:
                value = decode(json.loads(body))
            except _InexactPointNumberError as error:
                return _failed(operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, str(error))
            except (ValueError, TypeError, UnicodeDecodeError):
                return _failed(
                    operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "response was malformed"
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()

    async def _credential_headers(self, call: Call, operation: str) -> dict[str, str] | Failure:
        try:
            credentials = await self.credentials.resolve(call)
            api_key = credentials.api_key.reveal()
            application_key = credentials.application_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError, ReauthorizationRequiredError):
            return _monitor_failure(
                operation, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        if (
            not api_key
            or not application_key
            or not is_header_safe_credential(api_key)
            or not is_header_safe_credential(application_key)
        ):
            return _monitor_failure(
                operation, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        return {"DD-API-KEY": api_key, "DD-APPLICATION-KEY": application_key, "Accept": "application/json"}

    async def _monitor_exchange(
        self, call: Call, operation: str, method: str, path: str, body: bytes | None = None
    ) -> _MonitorExchange:
        headers = await self._credential_headers(call, operation)
        if isinstance(headers, Failure):
            return _MonitorExchange(local_failure=headers)
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, headers=headers, content=body
            )
        except (httpx.HTTPError, ValueError):
            return _MonitorExchange(
                local_failure=_monitor_failure(
                    operation, FailureKind.LOCAL_DEFECT, "request could not be built"
                )
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _MonitorExchange(error="request")
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if _should_retry_monitor(status):
                return _MonitorExchange(status, delay=delay)
            limit = self.max_response_bytes
            if operation == "createMonitor" and method == "POST" and status not in (200, 201):
                limit = MAX_ERROR_BODY_BYTES
            try:
                response_body = await read_bounded_body(response, limit)
            except BodyTooLargeError:
                return _MonitorExchange(status, error="too_large", delay=delay)
            except ProviderTransportError:
                return _MonitorExchange(status, error="interrupted", delay=delay)
            return _MonitorExchange(status, response_body, delay)
        finally:
            await response.aclose()

    async def _dispatch_monitor(self, call: Call, body: bytes, _deadline: datetime) -> _MonitorExchange:
        return await self._monitor_exchange(call, "createMonitor", "POST", "/api/v1/monitor", body)


class QueryMetricsOperation:
    """Query metric timeseries over an explicit Unix-second interval."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Datadog client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return QUERY_METRICS_DEFINITION

    async def invoke(self, call: Call, input: QueryMetricsInput) -> QueryAttempt[MetricsQuery]:
        """Validate the interval and query, read once, then select a branch or safe retry."""
        operation = QUERY_METRICS_OPERATION_ID
        if (
            not isinstance(input, QueryMetricsInput)
            or type(input.from_seconds) is not int
            or type(input.to_seconds) is not int
            or not isinstance(input.query, str)
            or input.from_seconds <= 0
            or input.to_seconds <= input.from_seconds
            or not input.query.strip()
        ):
            return _failed(
                operation,
                DEFECT,
                MetricsQuery(),
                FailureKind.VALIDATION,
                "from, to, and query are required; to must follow from",
            )
        query = urlencode(
            sorted(
                {"from": str(input.from_seconds), "to": str(input.to_seconds), "query": input.query}.items()
            )
        )
        return await self.client.execute_query(
            call, operation, "/api/v1/query?" + query, MetricsQuery(), QUERIED, _decode_metrics
        )


class ListMonitorsOperation:
    """Read one page of Datadog monitors."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Datadog client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_MONITORS_DEFINITION

    async def invoke(self, call: Call, input: ListMonitorsInput) -> QueryAttempt[MonitorsPage]:
        """Validate the page, read once, then select a branch or safe retry."""
        operation = LIST_MONITORS_OPERATION_ID
        if (
            not isinstance(input, ListMonitorsInput)
            or type(input.page) is not int
            or type(input.page_size) is not int
            or input.page < 0
            or not 0 <= input.page_size <= 1000
        ):
            return _failed(
                operation,
                DEFECT,
                MonitorsPage(),
                FailureKind.VALIDATION,
                "page must be nonnegative and pageSize at most 1000",
            )
        query = urlencode({"page": str(input.page), "page_size": str(input.page_size or 100)})
        return await self.client.execute_query(
            call, operation, "/api/v1/monitor?" + query, MonitorsPage(), LISTED, _decode_monitors
        )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_metrics(document: Any) -> MetricsQuery:
    document = _object(document)
    series = document.get("series")
    if _string(document, "status") != "ok" or not isinstance(series, list):
        raise ValueError
    return MetricsQuery("ok", tuple(_decode_series(item, index) for index, item in enumerate(series)))


def _decode_series(document: Any, series_index: int) -> MetricSeries:
    document = _object(document)
    points = document.get("pointlist")
    if points is None:
        points = []
    if not isinstance(points, list):
        raise ValueError
    return MetricSeries(
        _string(document, "metric"),
        tuple(_decode_point(point, series_index, index) for index, point in enumerate(points)),
    )


def _decode_point(point: Any, series_index: int, point_index: int) -> tuple[int | float | None, ...]:
    if point is None:
        return ()
    if not isinstance(point, list) or any(
        value is not None and type(value) not in (int, float) for value in point
    ):
        raise ValueError
    values: list[int | float | None] = []
    for value_index, value in enumerate(point):
        field = f"series[{series_index}].pointlist[{point_index}][{value_index}]"
        if type(value) is int:
            inexact_message = f"{field} cannot be represented exactly as a Go number"
            try:
                go_number = float(value)
            except OverflowError as error:
                raise _InexactPointNumberError(inexact_message) from error
            if not math.isfinite(go_number) or int(go_number) != value:
                raise _InexactPointNumberError(inexact_message)
        elif type(value) is float:
            if not math.isfinite(value):
                raise _InexactPointNumberError(f"{field} is not a finite JSON number")
            if value.is_integer() and abs(value) < 1e21 and math.copysign(1, value) > 0:
                value = int(value)
        values.append(value)
    return tuple(values)


def _decode_monitors(document: Any) -> MonitorsPage:
    if not isinstance(document, list):
        raise ValueError
    monitors = []
    for item in map(_object, document):
        monitor_id = item.get("id")
        if monitor_id is None:
            monitor_id = 0
        if type(monitor_id) is not int:
            raise ValueError
        monitors.append(
            Monitor(monitor_id, _string(item, "name"), _string(item, "type"), _string(item, "overall_state"))
        )
    return MonitorsPage(tuple(monitors))


def _object(value: Any) -> dict[str, Any]:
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


Config.__doc__ = (
    "Datadog HTTP settings; base_url selects the Datadog site; zero or blank values use defaults."
)
Credentials.__doc__ = "Datadog API and application keys, resolved anew for every provider attempt."


@dataclass(frozen=True, slots=True)
class _MonitorExchange:
    status: int = 0
    body: bytes = b""
    delay: float = 0
    error: str = ""
    local_failure: Failure | None = None


class GetMonitorOperation:
    """Read one monitor's public identity and overall state."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated get-monitor contract."""
        return GET_MONITOR_DEFINITION

    async def invoke(self, call: Call, input: GetMonitorInput) -> QueryAttempt[Monitor]:
        """Validate the monitor ID and return its matching metadata."""
        if not _is_monitor_id(input.monitor_id):
            return _failed(
                "getMonitor", DEFECT, Monitor(), FailureKind.VALIDATION, "monitorId must be positive"
            )
        return await self.client.execute_query(
            call,
            "getMonitor",
            _monitor_path(input.monitor_id),
            Monitor(),
            "found",
            partial(_monitor_for_id, input.monitor_id),
            not_found="notFound",
        )


class UpdateMonitorOperation:
    """Set selected monitor fields to absolute values."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update contract."""
        return UPDATE_MONITOR_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateMonitorInput) -> IdempotencyKey:
        """Correlate the repeat-safe update with the Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateMonitorInput) -> MutationAttempt[Monitor]:
        """Send a validated absolute update and check the returned monitor ID."""
        fields = {
            key: value
            for key, value in (("name", input.name), ("message", input.message), ("query", input.query))
            if value is not None
        }
        if (
            not _is_monitor_id(input.monitor_id)
            or not fields
            or not all(
                _valid_monitor_text(value, allow_blank=(key == "message")) for key, value in fields.items()
            )
        ):
            return _monitor_branch(
                "updateMonitor",
                DEFECT,
                Monitor(),
                FailureKind.VALIDATION,
                "a positive monitorId and at least one valid field are required",
            )
        body = _encode_monitor_body(fields)
        if len(body) > 1 << 20:
            return _monitor_branch(
                "updateMonitor",
                DEFECT,
                Monitor(),
                FailureKind.VALIDATION,
                "monitor update exceeds the 1 MiB request limit",
            )
        response = await self.client._monitor_exchange(
            call, "updateMonitor", "PUT", _monitor_path(input.monitor_id), body
        )
        return _monitor_write_result(
            "updateMonitor", response, "updated", Monitor(), partial(_monitor_for_id, input.monitor_id)
        )


class DeleteMonitorOperation:
    """Delete one monitor by ID without forcing dependent deletions."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deletion contract."""
        return DELETE_MONITOR_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteMonitorInput) -> IdempotencyKey:
        """Correlate the repeat-safe delete with the Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteMonitorInput) -> MutationAttempt[DeletedMonitor]:
        """Delete a monitor and verify the provider's confirmation ID."""
        if not _is_monitor_id(input.monitor_id):
            return _monitor_branch(
                "deleteMonitor",
                DEFECT,
                DeletedMonitor(),
                FailureKind.VALIDATION,
                "monitorId must be positive",
            )
        response = await self.client._monitor_exchange(
            call, "deleteMonitor", "DELETE", _monitor_path(input.monitor_id)
        )
        return _monitor_write_result(
            "deleteMonitor",
            response,
            "deleted",
            DeletedMonitor(),
            partial(_deleted_monitor_for_id, input.monitor_id),
        )


class CreateMonitorOperation:
    """Create a metric monitor with a durable limit on possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated creation contract."""
        return CREATE_MONITOR_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateMonitorInput) -> IdempotencyKey:
        """Use the stable Dex call ID for dispatch checkpoints."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateMonitorInput) -> MutationAttempt[Monitor]:
        """Confirm any checkpointed monitor before sending a new request."""
        operation = "createMonitor"
        if not all(_valid_monitor_text(value) for value in (input.name, input.query, input.message)):
            return _monitor_branch(
                operation,
                DEFECT,
                Monitor(),
                FailureKind.VALIDATION,
                "name, metric query, and message must be valid nonblank UTF-8",
            )
        try:
            fence = Fence(
                call, CREATE_MONITOR_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _monitor_branch(
                operation,
                DEFECT,
                Monitor(),
                FailureKind.LOCAL_DEFECT,
                "monitor creation checkpoint could not be initialized",
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _monitor_retry(
                operation, FailureKind.AVAILABILITY, "monitor creation checkpoint is unreadable"
            )
        provider_id = decision.marker.provider_id if decision.marker else ""
        if provider_id:
            return await self._read_created_monitor(call, input.name, provider_id)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain_monitor(
                call, "earlier monitor creation may have applied without a confirmed ID"
            )
        prior = decision.prior_send_upper_bound
        if isinstance(await self.client._credential_headers(call, operation), Failure):
            if prior:
                return _monitor_retry(
                    operation, FailureKind.AVAILABILITY, "earlier monitor creation may have succeeded"
                )
            if decision.kind == DecisionKind.SEND_ALLOWED:
                try:
                    await fence.record_not_sent()
                except CheckpointError:
                    # A failed checkpoint cannot establish that another send is safe.
                    pass
            return _monitor_branch(
                operation,
                DEFECT,
                Monitor(),
                FailureKind.AUTHENTICATION,
                "Datadog credentials are unavailable or invalid",
            )
        body = _encode_monitor_body(
            {"name": input.name, "type": "metric alert", "query": input.query, "message": input.message}
        )
        if len(body) > 1 << 20:
            return _monitor_branch(
                operation, DEFECT, Monitor(), FailureKind.VALIDATION, "monitor request exceeds the size limit"
            )
        try:
            reply = await fence.dispatch(partial(self.client._dispatch_monitor, call, body))
        except (CheckpointError, InsufficientAttemptTimeError, TimeoutError):
            return _monitor_retry(
                operation, FailureKind.AVAILABILITY, "monitor creation was not dispatched after checkpoint"
            )
        if reply.local_failure:
            await _record_resend(fence)
            return _monitor_retry(
                operation, reply.local_failure.kind, "Datadog credentials became unavailable before dispatch"
            )
        if reply.status in (429, 503):
            await _record_resend(fence)
            return _monitor_status_retry(operation, reply)
        if reply.error == "request" or reply.status == 408 or reply.status >= 500:
            return _unknown_monitor(call, prior, "Datadog monitor creation outcome is unknown", reply.delay)
        if reply.status not in (200, 201):
            if reply.error or prior or not _is_definite_refusal(reply):
                return _unknown_monitor(
                    call, prior, "earlier monitor creation may have applied before a later refusal"
                )
            if not await _record_resend(fence):
                return _monitor_retry(operation, FailureKind.AVAILABILITY, "refusal checkpoint unavailable")
            return _monitor_branch(
                operation,
                PROVIDER_REJECTED,
                Monitor(),
                _STATUS_KINDS.get(reply.status, FailureKind.PROVIDER_REJECTION),
                f"Datadog rejected monitor creation with HTTP {reply.status}",
            )
        if reply.error:
            return _unknown_monitor(
                call, prior, "Datadog accepted monitor creation without a usable response"
            )
        try:
            monitor = _decode_monitor(json.loads(reply.body))
        except (ValueError, TypeError):
            return _unknown_monitor(
                call, prior, "Datadog accepted monitor creation without a confirmed monitor ID"
            )
        if not _is_monitor_id(monitor.id):
            return _unknown_monitor(
                call, prior, "Datadog accepted monitor creation without a confirmed monitor ID"
            )
        monitor_id = str(monitor.id)
        try:
            await fence.record_provider_id(monitor_id)
        except CheckpointError:
            # The original send claim remains available.
            pass
        if monitor.name != input.name or monitor.type != "metric alert":
            return await self._read_created_monitor(call, input.name, monitor_id)
        return MutationAttempt.branch_result("created", monitor, _monitor_receipt(call, monitor_id))

    async def _read_created_monitor(self, call: Call, name: str, monitor_id: str) -> MutationAttempt[Monitor]:
        operation = "createMonitor"
        if not monitor_id.isascii() or not monitor_id.isdecimal() or not _is_monitor_id(int(monitor_id)):
            return _uncertain_monitor(call, "created monitor identity differs from the request")
        reply = await self.client._monitor_exchange(call, operation, "GET", "/api/v1/monitor/" + monitor_id)
        if reply.local_failure or reply.error == "request":
            return _monitor_retry(
                operation, FailureKind.AVAILABILITY, "created monitor read-back is unavailable"
            )
        if _should_retry_monitor(reply.status):
            return _monitor_status_retry(operation, reply)
        if reply.status != 200:
            return _uncertain_monitor(call, "created monitor could not be read back")
        if reply.error:
            return _monitor_retry(
                operation, FailureKind.PROTOCOL, "created monitor read-back was interrupted"
            )
        try:
            monitor = _decode_monitor(json.loads(reply.body))
        except (ValueError, TypeError):
            return _uncertain_monitor(call, "created monitor identity differs from the request")
        if str(monitor.id) != monitor_id or monitor.name != name or monitor.type != "metric alert":
            return _uncertain_monitor(call, "created monitor identity differs from the request")
        return MutationAttempt.branch_result("created", monitor, _monitor_receipt(call, monitor_id))


def _is_monitor_id(value: object) -> bool:
    return type(value) is int and 0 < value < 2**63


def _monitor_path(monitor_id: int) -> str:
    return f"/api/v1/monitor/{monitor_id}"


def _valid_monitor_text(value: str, allow_blank: bool = False) -> bool:
    try:
        return (allow_blank or bool(value.strip())) and len(value.encode()) <= 100_000
    except UnicodeError:
        return False


def _encode_monitor_body(fields: dict[str, str]) -> bytes:
    return (
        json.dumps(fields, separators=(",", ":"), ensure_ascii=False)
        .translate({ord(ch): f"\\u{ord(ch):04x}" for ch in "<>&\u2028\u2029"})
        .encode()
    )


def _decode_monitor(document: Any) -> Monitor:
    item = _object(document)
    monitor_id = item.get("id")
    if monitor_id is None:
        monitor_id = 0
    if type(monitor_id) is not int or not -(2**63) <= monitor_id < 2**63:
        raise ValueError("invalid monitor ID")
    return Monitor(monitor_id, _string(item, "name"), _string(item, "type"), _string(item, "overall_state"))


def _monitor_for_id(monitor_id: int, document: Any) -> Monitor:
    monitor = _decode_monitor(document)
    if monitor.id != monitor_id or not monitor.name.strip() or not monitor.type.strip():
        raise ValueError("invalid monitor identity")
    return monitor


def _deleted_monitor_for_id(monitor_id: int, document: Any) -> DeletedMonitor:
    deleted_id = _object(document).get("deleted_monitor_id")
    if type(deleted_id) is not int or deleted_id != monitor_id:
        raise ValueError("invalid deleted monitor identity")
    return DeletedMonitor(monitor_id)


def _should_retry_monitor(status: int) -> bool:
    return status in (408, 409, 429) or status >= 500


def _is_definite_refusal(reply: _MonitorExchange) -> bool:
    if reply.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        body = _object(json.loads(reply.body))
    except (ValueError, TypeError):
        return False
    errors = body.get("errors")
    return (
        "id" not in body
        and isinstance(errors, list)
        and all(isinstance(item, str) or item is None for item in errors)
        and any(isinstance(item, str) and item.strip() for item in errors)
    )


def _monitor_write_result(
    operation: str, reply: _MonitorExchange, happy: str, empty: Output, decode: Callable[[Any], Output]
) -> MutationAttempt[Output]:
    if reply.local_failure:
        return MutationAttempt.branch_result(DEFECT, empty, Receipt(), reply.local_failure)
    if reply.error == "request":
        return _monitor_retry(operation, FailureKind.TRANSPORT, "Datadog request failed")
    if _should_retry_monitor(reply.status):
        return _monitor_status_retry(operation, reply)
    if reply.status != 200:
        if reply.error or not _is_definite_refusal(reply):
            return _monitor_retry(operation, FailureKind.AVAILABILITY, "Datadog write outcome is unknown")
        branch = "notFound" if reply.status == 404 else PROVIDER_REJECTED
        return _monitor_branch(
            operation,
            branch,
            empty,
            _STATUS_KINDS.get(reply.status, FailureKind.PROVIDER_REJECTION),
            f"Datadog returned HTTP {reply.status}",
        )
    if reply.error == "too_large":
        return _monitor_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, "Datadog response exceeded the configured limit"
        )
    if reply.error:
        return _monitor_retry(operation, FailureKind.TRANSPORT, "Datadog response was interrupted")
    try:
        value = decode(json.loads(reply.body))
    except (ValueError, TypeError):
        return _monitor_retry(operation, FailureKind.PROTOCOL, "Datadog returned an invalid monitor response")
    return MutationAttempt.branch_result(happy, value, Receipt())


def _monitor_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _monitor_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _monitor_failure(operation, kind, message))


def _monitor_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_monitor_failure(operation, kind, message), delay)


def _monitor_status_retry(operation: str, reply: _MonitorExchange) -> MutationAttempt[Output]:
    kind = FailureKind.RATE_LIMIT if reply.status == 429 else FailureKind.AVAILABILITY
    return _monitor_retry(operation, kind, f"Datadog returned HTTP {reply.status}", reply.delay)


def _monitor_receipt(call: Call, monitor_id: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider=CONNECTOR_ID,
        provider_object_id=monitor_id,
        observed_at=datetime.now(UTC),
    )


def _uncertain_monitor(call: Call, message: str) -> MutationAttempt[Monitor]:
    return MutationAttempt.uncertain(
        Monitor(),
        _monitor_failure("createMonitor", FailureKind.TRANSPORT, message),
        _monitor_receipt(call, ""),
    )


def _unknown_monitor(call: Call, prior: int, message: str, delay: float = 0) -> MutationAttempt[Monitor]:
    if prior + 1 >= call.max_sends:
        return _uncertain_monitor(call, message)
    return _monitor_retry("createMonitor", FailureKind.AVAILABILITY, message, delay)


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True
