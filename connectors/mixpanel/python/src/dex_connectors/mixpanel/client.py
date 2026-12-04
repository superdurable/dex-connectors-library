# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Mixpanel event imports, raw exports, and Query API reads with Go-compatible failure classification."""

import base64
import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC, date, datetime
from datetime import timedelta as timedelta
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
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from ._generated.config import Config as _GeneratedConfig
from ._generated.config import Credentials as _GeneratedCredentials
from ._generated.definitions import CONNECTOR_ID as CONNECTOR_ID
from ._generated.definitions import DEFECT as DEFECT
from ._generated.definitions import EXPORT_EVENTS_DEFINITION as EXPORT_EVENTS_DEFINITION
from ._generated.definitions import EXPORT_EVENTS_OPERATION_ID as EXPORT_EVENTS_OPERATION_ID
from ._generated.definitions import EXPORTED as EXPORTED
from ._generated.definitions import IMPORTED as IMPORTED
from ._generated.definitions import INVALID_RESPONSE as INVALID_RESPONSE
from ._generated.definitions import LIST_SAVED_COHORTS_DEFINITION as LIST_SAVED_COHORTS_DEFINITION
from ._generated.definitions import LISTED as LISTED
from ._generated.definitions import PROVIDER_REJECTED as PROVIDER_REJECTED
from ._generated.definitions import QUERIED as QUERIED
from ._generated.definitions import QUERY_PROFILES_DEFINITION as QUERY_PROFILES_DEFINITION
from ._generated.definitions import TRACK_EVENT_DEFINITION as TRACK_EVENT_DEFINITION
from ._generated.definitions import TRACK_EVENT_OPERATION_ID as TRACK_EVENT_OPERATION_ID
from .models import (
    EventImportResult,
    ExportedEvent,
    ExportedEvents,
    ExportEventsInput,
    ListSavedCohortsInput,
    QueriedProfiles,
    QueryProfilesInput,
    SavedCohort,
    SavedCohorts,
    TrackEventInput,
)

_DEFAULT_BASE_URL = "https://api.mixpanel.com"
_DEFAULT_EXPORT_BASE_URL = "https://data.mixpanel.com/api/2.0"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_MAX_IMPORT_PAYLOAD_BYTES = 1 << 20
_MAX_EXPORT_DAYS = 30
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_RESERVED_PROPERTY_NAMES = frozenset({"time", "distinct_id", "$insert_id", "ip"})


class Config(_GeneratedConfig):
    """Mixpanel project and HTTP settings; zero or blank values use manifest defaults."""

    __slots__ = ()


class Credentials(_GeneratedCredentials):
    """Mixpanel service-account username and secret, resolved anew for every provider attempt."""

    __slots__ = ()


@dataclass(frozen=True, slots=True)
class _ProviderReply:
    """A successful HTTP 200 body, or the non-200 status that selects providerRejected."""

    status: int
    body: bytes


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Mixpanel configuration is required")
        if credentials is None:
            raise ValueError("Mixpanel credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Mixpanel timeout and maxResponseBytes must be positive")
        if type(config.project_id) is not int or config.project_id <= 0:
            raise ValueError("Mixpanel project ID must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.export_base_url = validate_base_url(config.export_base_url or _DEFAULT_EXPORT_BASE_URL)
        self.query_base_url = validate_base_url(config.query_base_url or "https://mixpanel.com/api/query")
        self.project_id = config.project_id
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def track_event(self) -> "TrackEventOperation":
        """Bind the deduplicated event import Mutation to this client."""
        return TrackEventOperation(self)

    def export_events(self) -> "ExportEventsOperation":
        """Bind the bounded raw export Query to this client."""
        return ExportEventsOperation(self)

    def query_profiles(self) -> "QueryProfilesOperation":
        """Bind a read of profile identities for one distinct ID."""
        return QueryProfilesOperation(self)

    def list_saved_cohorts(self) -> "ListSavedCohortsOperation":
        """Bind a bounded read of saved cohort metadata."""
        return ListSavedCohortsOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def send(
        self, call: Call, operation: str, method: str, address: str, body: bytes | None
    ) -> _ProviderReply | Failure | tuple[Failure, float]:
        """Send one request; a tuple means retry, a Failure with kind AUTHENTICATION or
        LOCAL_DEFECT means defect, and any other Failure means invalidResponse."""
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if not _is_terminal_credential_error(error):
                # A passing credential outage sent nothing, so the attempt retries.
                message = "Mixpanel credentials are temporarily unavailable"
                return (_failure(operation, FailureKind.AVAILABILITY, message), 0.0)
            credentials = None
        username = "" if credentials is None else credentials.service_account_username.reveal()
        secret = "" if credentials is None else credentials.service_account_secret.reveal()
        if (
            not username
            or not secret
            or not is_header_safe_credential(username)
            or not is_header_safe_credential(secret)
        ):
            return _failure(
                operation, FailureKind.AUTHENTICATION, "Mixpanel credentials are unavailable or invalid"
            )
        basic = base64.b64encode(f"{username}:{secret}".encode()).decode()
        headers = {
            "Authorization": "Basic " + basic,
            "Accept": "text/plain" if method == "GET" else "application/json",
        }
        if operation == "queryProfiles":
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        elif method == "POST" and body:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(method, address, content=body, headers=headers)
        except (httpx.HTTPError, ValueError, TypeError):
            return _failure(operation, FailureKind.LOCAL_DEFECT, "Mixpanel request could not be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _failure(operation, FailureKind.TRANSPORT, "Mixpanel response is unavailable"), 0.0
        try:
            status = response.status_code
            if status in (408, 409, 429) or status >= 500:
                return (
                    _failure(operation, FailureKind.AVAILABILITY, "Mixpanel is temporarily unavailable"),
                    parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC)),
                )
            if status != 200:
                return _ProviderReply(status, b"")
            try:
                return _ProviderReply(status, await read_bounded_body(response, self.max_response_bytes))
            except BodyTooLargeError:
                return _failure(
                    operation, FailureKind.RESPONSE_TOO_LARGE, "Mixpanel response exceeded the limit"
                )
            except ProviderTransportError:
                return _failure(operation, FailureKind.AVAILABILITY, "Mixpanel response was interrupted"), 0.0
        finally:
            await response.aclose()


class TrackEventOperation:
    """Import one event; Mixpanel deduplicates repeats by event, time, distinct_id, and $insert_id."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Mixpanel client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return TRACK_EVENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: TrackEventInput) -> IdempotencyKey:
        """Derive a UUID-shaped 36-byte $insert_id from the SHA-256 of Dex's call ID."""
        part = hashlib.sha256(str(call_id).encode()).hexdigest()[:32]
        return IdempotencyKey(f"{part[:8]}-{part[8:12]}-{part[12:16]}-{part[16:20]}-{part[20:]}")

    async def invoke(self, call: Call, input: TrackEventInput) -> MutationAttempt[EventImportResult]:
        """Validate, import one event strictly, then select a branch or safe retry."""
        operation = TRACK_EVENT_OPERATION_ID
        if (
            not isinstance(input, TrackEventInput)
            or not isinstance(input.event, str)
            or not input.event.strip()
            or not isinstance(input.distinct_id, str)
            or not input.distinct_id.strip()
            or type(input.time) is not int
            or not 0 < input.time < (1 << 63)
            or len(str(call.idempotency_key or "")) != 36
        ):
            return _mutation_branch(
                DEFECT,
                FailureKind.VALIDATION,
                "event, distinctID, time, and stable call identity are required",
            )
        properties: dict[str, Any] = {
            "time": input.time,
            "distinct_id": input.distinct_id,
            "$insert_id": str(call.idempotency_key),
            "ip": 0,
        }
        for key, value in (input.properties or {}).items():
            if not isinstance(key, str) or key in _RESERVED_PROPERTY_NAMES or not key.strip():
                return _mutation_branch(
                    DEFECT, FailureKind.VALIDATION, "event properties include a reserved or blank name"
                )
            properties[key] = value
        try:
            payload = (
                json.dumps(
                    [{"event": input.event, "properties": properties}],
                    separators=(",", ":"),
                    ensure_ascii=False,
                )
                .translate({ord(char): f"\\u{ord(char):04x}" for char in "<>&\u2028\u2029"})
                .encode()
            )
        except (TypeError, ValueError):
            payload = b""
        if not payload or len(payload) >= _MAX_IMPORT_PAYLOAD_BYTES:
            return _mutation_branch(DEFECT, FailureKind.VALIDATION, "event payload is invalid or too large")
        query = urlencode({"project_id": str(self.client.project_id), "strict": "1"})
        reply = await self.client.send(
            call, operation, "POST", f"{self.client.base_url}/import?{query}", payload
        )
        if isinstance(reply, tuple):
            return MutationAttempt.retry(reply[0], reply[1])
        if isinstance(reply, Failure):
            if _is_local_failure(reply):
                return MutationAttempt.branch_result(DEFECT, EventImportResult(), Receipt(), reply)
            # The $insert_id deduplicates a resend, so an oversized confirmation retries.
            return MutationAttempt.retry(reply)
        if reply.status != 200:
            if reply.status not in _DEFINITE_REFUSAL_STATUSES:
                return MutationAttempt.retry(
                    _failure(
                        operation,
                        FailureKind.AVAILABILITY,
                        f"Mixpanel answered event import with HTTP {reply.status}, so its outcome is unknown",
                    )
                )
            return _mutation_branch(
                PROVIDER_REJECTED,
                _rejection_kind(reply.status),
                f"Mixpanel rejected event import with HTTP {reply.status}",
            )
        if not _is_import_confirmation(reply.body):
            return MutationAttempt.retry(
                _failure(operation, FailureKind.PROTOCOL, "Mixpanel returned an unusable import confirmation")
            )
        return MutationAttempt.branch_result(IMPORTED, EventImportResult(True), Receipt())


class ExportEventsOperation:
    """Download bounded raw JSONL events without arbitrary properties."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Mixpanel client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return EXPORT_EVENTS_DEFINITION

    async def invoke(self, call: Call, input: ExportEventsInput) -> QueryAttempt[ExportedEvents]:
        """Validate the range, export once, then select a branch or safe retry."""
        operation = EXPORT_EVENTS_OPERATION_ID
        if not isinstance(input, ExportEventsInput) or not _is_valid_export_input(input):
            return _query_branch(DEFECT, FailureKind.VALIDATION, "date range and limit must be valid")
        query = urlencode(
            {
                "from_date": input.from_date,
                "limit": str(input.limit),
                "project_id": str(self.client.project_id),
                "to_date": input.to_date,
            }
        )
        reply = await self.client.send(
            call, operation, "GET", f"{self.client.export_base_url}/export?{query}", None
        )
        if isinstance(reply, tuple):
            return QueryAttempt.retry(reply[0], reply[1])
        if isinstance(reply, Failure):
            branch = DEFECT if _is_local_failure(reply) else INVALID_RESPONSE
            return QueryAttempt.branch_result(branch, ExportedEvents(), Receipt(), reply)
        if reply.status != 200:
            return _query_branch(
                PROVIDER_REJECTED,
                _rejection_kind(reply.status),
                f"Mixpanel rejected raw export with HTTP {reply.status}",
            )
        events: list[ExportedEvent] = []
        for line in reply.body.split(b"\n"):
            if not line.strip():
                continue
            try:
                event = _decode_exported_event(
                    json.loads(
                        line.decode("utf-8", "replace"),
                        object_hook=_lowercase_fields,
                        parse_constant=_reject_json_constant,
                    )
                )
            except (ValueError, TypeError, UnicodeDecodeError):
                return _query_branch(
                    INVALID_RESPONSE, FailureKind.PROTOCOL, "Mixpanel returned invalid JSONL"
                )
            events.append(event)
            if len(events) > input.limit:
                return _query_branch(
                    INVALID_RESPONSE, FailureKind.PROTOCOL, "Mixpanel returned more events than requested"
                )
        return QueryAttempt.branch_result(EXPORTED, ExportedEvents(tuple(events)), Receipt())


def _is_valid_export_input(input: ExportEventsInput) -> bool:
    if type(input.limit) is not int or not 1 <= input.limit <= 100:
        return False
    if not all(
        isinstance(value, str) and _ISO_DATE.fullmatch(value) for value in (input.from_date, input.to_date)
    ):
        return False
    try:
        from_date = date.fromisoformat(input.from_date)
        to_date = date.fromisoformat(input.to_date)
    except ValueError:
        return False
    return from_date <= to_date and (to_date - from_date).days <= _MAX_EXPORT_DAYS


def _is_import_confirmation(body: bytes) -> bool:
    try:
        answer = json.loads(
            body.decode("utf-8", "replace"),
            object_hook=_lowercase_fields,
            parse_constant=_reject_json_constant,
        )
    except (ValueError, UnicodeDecodeError):
        return False
    return (
        isinstance(answer, dict)
        and type(answer.get("code")) is int
        and answer.get("code") == 200
        and type(answer.get("num_records_imported")) is int
        and answer.get("num_records_imported") == 1
        and answer.get("status") == "OK"
    )


def _decode_exported_event(document: Any) -> ExportedEvent:
    if not isinstance(document, dict):
        raise ValueError
    event = document.get("event")
    properties = document.get("properties")
    if properties is None:
        properties = {}
    if not isinstance(event, str) or not event or not isinstance(properties, dict):
        raise ValueError
    distinct_id = properties.get("distinct_id")
    insert_id = properties.get("$insert_id")
    distinct_id = "" if distinct_id is None else distinct_id
    insert_id = "" if insert_id is None else insert_id
    time = _wire_integer(properties.get("time"))
    if not isinstance(distinct_id, str) or not isinstance(insert_id, str) or type(time) is not int:
        raise ValueError
    return ExportedEvent(event, distinct_id, time, insert_id)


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


def _is_local_failure(failure: Failure) -> bool:
    return failure.kind in (FailureKind.AUTHENTICATION, FailureKind.LOCAL_DEFECT)


def _rejection_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _query_branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[ExportedEvents]:
    return QueryAttempt.branch_result(
        branch, ExportedEvents(), Receipt(), _failure(EXPORT_EVENTS_OPERATION_ID, kind, message)
    )


def _mutation_branch(branch: str, kind: FailureKind, message: str) -> MutationAttempt[EventImportResult]:
    return MutationAttempt.branch_result(
        branch, EventImportResult(), Receipt(), _failure(TRACK_EVENT_OPERATION_ID, kind, message)
    )


class QueryProfilesOperation:
    """Read at most one identity, excluding private profile properties."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Mixpanel client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the profile query identity, branches, and retry defaults."""
        return QUERY_PROFILES_DEFINITION

    async def invoke(self, call: Call, input: QueryProfilesInput) -> QueryAttempt[QueriedProfiles]:
        """Query one distinct ID and preserve the spelling of numeric identities."""
        operation = "queryProfiles"
        empty = QueriedProfiles()
        if (
            not isinstance(input, QueryProfilesInput)
            or not isinstance(input.distinct_id, str)
            or not input.distinct_id.strip()
        ):
            return QueryAttempt.branch_result(
                DEFECT,
                empty,
                Receipt(),
                _failure(operation, FailureKind.VALIDATION, "distinctID is required"),
            )
        address = f"{self.client.query_base_url}/engage?project_id={self.client.project_id}"
        form = urlencode({"distinct_id": input.distinct_id}).encode()
        reply = await self.client.send(call, operation, "POST", address, form)
        if not isinstance(reply, _ProviderReply) or reply.status != 200:
            return _query_api_failure(operation, "profile", empty, reply)
        try:
            envelope = json.loads(
                reply.body.decode("utf-8", "replace"),
                parse_int=str,
                parse_float=str,
                parse_constant=_reject_json_constant,
                object_hook=_lowercase_fields,
            )
            if not isinstance(envelope, dict) or envelope.get("status") != "ok":
                raise ValueError
            rows = envelope.get("results")
            if (
                not isinstance(rows, list)
                or len(rows) > 1
                or (rows and rows[0] is not None and not isinstance(rows[0], dict))
            ):
                raise ValueError
        except (ValueError, RecursionError):
            return QueryAttempt.branch_result(
                INVALID_RESPONSE,
                empty,
                Receipt(),
                _failure(
                    operation, FailureKind.PROTOCOL, "Mixpanel returned an invalid profile query response"
                ),
            )
        if not rows:
            return QueryAttempt.branch_result(QUERIED, empty, Receipt())
        identity = (rows[0] or {}).get("$distinct_id")
        if not isinstance(identity, str) or not identity:
            return QueryAttempt.branch_result(
                INVALID_RESPONSE,
                empty,
                Receipt(),
                _failure(operation, FailureKind.PROTOCOL, "Mixpanel returned an invalid profile identity"),
            )
        return QueryAttempt.branch_result(QUERIED, QueriedProfiles((identity,)), Receipt())


class ListSavedCohortsOperation:
    """Read cohort ID, name, and count in provider order."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Mixpanel client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the saved cohort query identity, branches, and retry defaults."""
        return LIST_SAVED_COHORTS_DEFINITION

    async def invoke(self, call: Call, input: ListSavedCohortsInput) -> QueryAttempt[SavedCohorts]:
        """Validate the entire provider response before applying the caller's limit."""
        operation = "listSavedCohorts"
        empty = SavedCohorts()
        if (
            not isinstance(input, ListSavedCohortsInput)
            or type(input.limit) is not int
            or not 1 <= input.limit <= 1000
        ):
            return QueryAttempt.branch_result(
                DEFECT,
                empty,
                Receipt(),
                _failure(operation, FailureKind.VALIDATION, "limit must be from 1 through 1000"),
            )
        address = f"{self.client.query_base_url}/cohorts/list?project_id={self.client.project_id}"
        reply = await self.client.send(call, operation, "POST", address, None)
        if not isinstance(reply, _ProviderReply) or reply.status != 200:
            return _query_api_failure(operation, "cohort", empty, reply)
        try:
            rows = json.loads(
                reply.body.decode("utf-8", "replace"),
                parse_constant=_reject_json_constant,
                object_hook=_lowercase_fields,
            )
            if not isinstance(rows, list):
                raise ValueError
            cohorts = tuple(_saved_cohort(row) for row in rows)
        except (ValueError, RecursionError):
            return QueryAttempt.branch_result(
                INVALID_RESPONSE,
                empty,
                Receipt(),
                _failure(operation, FailureKind.PROTOCOL, "Mixpanel returned invalid saved cohorts"),
            )
        if any(cohort.id <= 0 or not cohort.name or cohort.count < 0 for cohort in cohorts):
            return QueryAttempt.branch_result(
                INVALID_RESPONSE,
                empty,
                Receipt(),
                _failure(operation, FailureKind.PROTOCOL, "Mixpanel returned invalid cohort metadata"),
            )
        return QueryAttempt.branch_result(LISTED, SavedCohorts(cohorts[: input.limit]), Receipt())


Output = TypeVar("Output")


def _query_api_failure(
    operation: str, resource: str, empty: Output, reply: _ProviderReply | Failure | tuple[Failure, float]
) -> QueryAttempt[Output]:
    if isinstance(reply, tuple):
        return QueryAttempt.retry(reply[0], reply[1])
    if isinstance(reply, Failure):
        branch = DEFECT if _is_local_failure(reply) else INVALID_RESPONSE
        return QueryAttempt.branch_result(branch, empty, Receipt(), reply)
    return QueryAttempt.branch_result(
        PROVIDER_REJECTED,
        empty,
        Receipt(),
        _failure(
            operation,
            _rejection_kind(reply.status),
            f"Mixpanel rejected {resource} query with HTTP {reply.status}",
        ),
    )


def _lowercase_fields(fields: dict[str, Any]) -> dict[str, Any]:
    return {name.lower(): value for name, value in fields.items()}


def _reject_json_constant(token: str) -> None:
    raise ValueError("Invalid JSON number")


def _saved_cohort(row: object) -> SavedCohort:
    if row is None:
        return SavedCohort()
    if not isinstance(row, dict):
        raise ValueError
    name = row.get("name")
    if name is not None and not isinstance(name, str):
        raise ValueError
    return SavedCohort(_wire_integer(row.get("id")), name or "", _wire_integer(row.get("count")))


def _wire_integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < (1 << 63):
        raise ValueError
    return value
