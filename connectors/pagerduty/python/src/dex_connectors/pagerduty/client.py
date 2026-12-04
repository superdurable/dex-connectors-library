# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""PagerDuty provider calls and Go-compatible branch classification."""

import json
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from functools import partial
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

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
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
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
    CREATE_INCIDENT_DEFINITION,
    CREATE_INCIDENT_NOTE_DEFINITION,
    GET_LOG_ENTRY_DEFINITION,
    GET_USER_DEFINITION,
    LIST_INCIDENT_NOTES_DEFINITION,
    LIST_LOG_ENTRIES_DEFINITION,
    UPDATE_INCIDENT_DEFINITION,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_INCIDENT_DEFINITION as GET_INCIDENT_DEFINITION,
)
from ._generated.definitions import (
    GET_INCIDENT_OPERATION_ID as GET_INCIDENT_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_INCIDENTS_DEFINITION as LIST_INCIDENTS_DEFINITION,
)
from ._generated.definitions import (
    LIST_INCIDENTS_OPERATION_ID as LIST_INCIDENTS_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from .models import (
    CreateIncidentInput,
    CreateIncidentNoteInput,
    GetIncidentInput,
    GetLogEntryInput,
    GetUserInput,
    Incident,
    IncidentNote,
    IncidentNotes,
    IncidentPage,
    ListIncidentNotesInput,
    ListIncidentsInput,
    ListLogEntriesInput,
    LogEntry,
    LogEntryPage,
    UpdateIncidentInput,
    User,
)

_DEFAULT_BASE_URL = "https://api.pagerduty.com"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152

Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("PagerDuty configuration is required")
        if credentials is None:
            raise ValueError("PagerDuty credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("PagerDuty timeout and max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_incidents(self) -> "ListIncidentsOperation":
        """Bind the incident list Query to this client."""
        return ListIncidentsOperation(self)

    def get_incident(self) -> "GetIncidentOperation":
        """Bind the incident lookup Query to this client."""
        return GetIncidentOperation(self)

    def list_incident_notes(self) -> "ListIncidentNotesOperation":
        """List notes on a PagerDuty incident."""
        return ListIncidentNotesOperation(self)

    def list_log_entries(self) -> "ListLogEntriesOperation":
        """Read a page of PagerDuty log entries."""
        return ListLogEntriesOperation(self)

    def get_log_entry(self) -> "GetLogEntryOperation":
        """Look up a PagerDuty log entry."""
        return GetLogEntryOperation(self)

    def get_user(self) -> "GetUserOperation":
        """Look up a PagerDuty user."""
        return GetUserOperation(self)

    def update_incident(self) -> "UpdateIncidentOperation":
        """Acknowledge or resolve a PagerDuty incident."""
        return UpdateIncidentOperation(self)

    def create_incident(self) -> "CreateIncidentOperation":
        """Create an incident using a stable incident key."""
        return CreateIncidentOperation(self)

    def create_incident_note(self) -> "CreateIncidentNoteOperation":
        """Attach a note to a PagerDuty incident."""
        return CreateIncidentNoteOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def _build_request(
        self, call: Call, method: str, path: str, body: dict[str, Any] | None = None, actor: str = ""
    ) -> httpx.Request:
        try:
            credentials = await self.credentials.resolve(call)
            token = credentials.api_key.reveal()
            if not token.strip() or not is_header_safe_credential(token):
                raise ValueError("invalid PagerDuty API key")
            headers = {
                "Authorization": "Token token=" + token,
                "Accept": "application/vnd.pagerduty+json;version=2",
                "User-Agent": "superdurable-pagerduty/0.1",
            }
            if actor:
                headers["From"] = actor
            return self.http_client.build_request(method, self.base_url + path, headers=headers, json=body)
        except (ValueError, LookupError, OSError, httpx.HTTPError, ReauthorizationRequiredError) as error:
            raise _CredentialsError from error

    async def _exchange_write(
        self, request: httpx.Request, deadline: datetime | None = None
    ) -> "_WriteResponse":
        response, _ = await send_traced(self.http_client, request)
        try:
            try:
                content = await read_bounded_body(response, self.max_response_bytes)
            except (BodyTooLargeError, httpx.HTTPError) as error:
                return _WriteResponse(
                    response.status_code,
                    _retry_after_seconds(response),
                    None,
                    isinstance(error, BodyTooLargeError),
                )
            try:
                document = json.loads(content)
            except (ValueError, UnicodeError):
                document = None
            return _WriteResponse(
                response.status_code,
                _retry_after_seconds(response),
                document if isinstance(document, dict) else {},
            )
        finally:
            await response.aclose()

    async def _read_back_incident(self, call: Call, service_id: str) -> Incident | None:
        key = str(call.idempotency_key)
        query = urlencode({"incident_key": key, "service_ids[]": service_id})
        try:
            request = await self._build_request(call, "GET", "/incidents?" + query)
            response = await self._exchange_write(request)
            page = response.document
            if response.status != 200 or page is None:
                return None
            incidents = _entries(page, "incidents")
            decoded = [(_decode_incident(item), _string(item, "incident_key")) for item in incidents]
            return next(
                (incident for incident, entry_key in decoded if incident.id and entry_key == key), None
            )
        except (_CredentialsError, ProviderTransportError, ValueError):
            return None

    async def _run_query(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        success: str,
        decode: Callable[[dict[str, Any]], Output],
        has_not_found_branch: bool = False,
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go runQuery helper."""
        try:
            request = await self._build_request(call, "GET", path)
        except _CredentialsError:
            return _branch(
                operation,
                DEFECT,
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials or request are invalid",
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return QueryAttempt.retry(
                _failure(operation, FailureKind.AVAILABILITY, "provider request failed")
            )
        try:
            status = response.status_code
            if status == 429:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.RATE_LIMIT, "provider rate limited the request"),
                    _retry_after_seconds(response),
                )
            if status == 408 or status >= 500:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.AVAILABILITY, "provider is temporarily unavailable"),
                    _retry_after_seconds(response),
                )
            if status == 404 and has_not_found_branch:
                return _branch(
                    operation, NOT_FOUND, empty, FailureKind.NOT_FOUND, "provider resource was not found"
                )
            if status != 200:
                return _branch(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected the request with HTTP {status}",
                )
            try:
                content = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _branch(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.AVAILABILITY, "provider response was interrupted")
                )
            try:
                document = json.loads(content)
                if not isinstance(document, dict):
                    raise ValueError
                value = decode(document)
            except (ValueError, TypeError, UnicodeDecodeError):
                return _branch(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.PROTOCOL,
                    "provider response is incomplete or malformed",
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class ListIncidentsOperation:
    """List one page of PagerDuty incidents."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("PagerDuty client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_INCIDENTS_DEFINITION

    async def invoke(self, call: Call, input: ListIncidentsInput) -> QueryAttempt[IncidentPage]:
        """Validate the page window, read once, then select a branch or safe retry."""
        operation = LIST_INCIDENTS_OPERATION_ID
        if (
            not isinstance(input, ListIncidentsInput)
            or type(input.limit) is not int
            or type(input.offset) is not int
        ):
            return _branch(
                operation, DEFECT, IncidentPage(), FailureKind.VALIDATION, "search input is invalid"
            )
        limit = input.limit or 25
        if limit < 1 or limit > 100 or input.offset < 0:
            return _branch(
                operation,
                DEFECT,
                IncidentPage(),
                FailureKind.VALIDATION,
                "limit must be 1–100 and offset nonnegative",
            )
        path = f"/incidents?limit={limit}&offset={input.offset}"
        return await self.client._run_query(
            call, operation, path, IncidentPage(), LISTED, _decode_incident_page
        )


class GetIncidentOperation:
    """Read one PagerDuty incident by ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("PagerDuty client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_INCIDENT_DEFINITION

    async def invoke(self, call: Call, input: GetIncidentInput) -> QueryAttempt[Incident]:
        """Validate the incident ID, read once, then select a branch or safe retry."""
        operation = GET_INCIDENT_OPERATION_ID
        if not isinstance(input, GetIncidentInput) or not isinstance(input.id, str) or not input.id.strip():
            return _branch(operation, DEFECT, Incident(), FailureKind.VALIDATION, "incident ID is required")
        path = "/incidents/" + _path_segment(input.id)
        return await self.client._run_query(
            call, operation, path, Incident(), FOUND, _decode_incident_envelope, has_not_found_branch=True
        )


class ListIncidentNotesOperation:
    """List notes on one incident in provider order."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the incident note list contract."""
        return LIST_INCIDENT_NOTES_DEFINITION

    async def invoke(self, call: Call, input: ListIncidentNotesInput) -> QueryAttempt[IncidentNotes]:
        """Validate the incident ID and retrieve its notes."""
        operation = "listIncidentNotes"
        if not input.incident_id.strip():
            return _branch(
                operation, DEFECT, IncidentNotes(), FailureKind.VALIDATION, "incident ID is required"
            )
        path = f"/incidents/{_path_segment(input.incident_id)}/notes"
        return await self.client._run_query(call, operation, path, IncidentNotes(), LISTED, _note_list, True)


class ListLogEntriesOperation:
    """Read one offset page of audit log entries."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the log entry list contract."""
        return LIST_LOG_ENTRIES_DEFINITION

    async def invoke(self, call: Call, input: ListLogEntriesInput) -> QueryAttempt[LogEntryPage]:
        """Apply the page defaults, then fetch one bounded page."""
        operation = "listLogEntries"
        limit = input.limit or 25
        if (
            type(limit) is not int
            or not 1 <= limit <= 100
            or type(input.offset) is not int
            or input.offset < 0
        ):
            return _branch(
                operation,
                DEFECT,
                LogEntryPage(),
                FailureKind.VALIDATION,
                "limit must be 1–100 and offset nonnegative",
            )
        return await self.client._run_query(
            call,
            operation,
            f"/log_entries?limit={limit}&offset={input.offset}",
            LogEntryPage(),
            LISTED,
            _log_page,
        )


class GetLogEntryOperation:
    """Read a PagerDuty audit log entry by ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the log entry lookup contract."""
        return GET_LOG_ENTRY_DEFINITION

    async def invoke(self, call: Call, input: GetLogEntryInput) -> QueryAttempt[LogEntry]:
        """Validate the ID, retrieve the entry, and require a provider ID."""
        operation = "getLogEntry"
        if not input.id.strip():
            return _branch(operation, DEFECT, LogEntry(), FailureKind.VALIDATION, "log entry ID is required")
        return await self.client._run_query(
            call, operation, f"/log_entries/{_path_segment(input.id)}", LogEntry(), FOUND, _log_envelope, True
        )


class GetUserOperation:
    """Read the selected profile fields of a PagerDuty user."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the user lookup contract."""
        return GET_USER_DEFINITION

    async def invoke(self, call: Call, input: GetUserInput) -> QueryAttempt[User]:
        """Validate the ID, retrieve the profile, and require a provider ID."""
        operation = "getUser"
        if not input.id.strip():
            return _branch(operation, DEFECT, User(), FailureKind.VALIDATION, "user ID is required")
        return await self.client._run_query(
            call, operation, f"/users/{_path_segment(input.id)}", User(), FOUND, _user_envelope, True
        )


class UpdateIncidentOperation:
    """Set an incident's absolute status to acknowledged or resolved."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the safely retryable update contract."""
        return UPDATE_INCIDENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateIncidentInput) -> IdempotencyKey:
        """Derive the stable mutation key from the Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateIncidentInput) -> MutationAttempt[Incident]:
        """Validate the actor and update the incident with a replay-safe PUT."""
        operation = "updateIncident"
        if (
            not input.id.strip()
            or not _valid_actor(input.from_user_email)
            or input.status not in ("acknowledged", "resolved")
        ):
            return _mutation_failure(
                operation,
                DEFECT,
                Incident(),
                FailureKind.VALIDATION,
                "incident ID, acknowledged or resolved status, and actor email are required",
            )
        body = {"incident": {"type": "incident_reference", "status": input.status}}
        try:
            request = await self.client._build_request(
                call, "PUT", f"/incidents/{_path_segment(input.id)}", body, input.from_user_email
            )
        except _CredentialsError:
            return _mutation_failure(
                operation,
                DEFECT,
                Incident(),
                FailureKind.AUTHENTICATION,
                "connection credentials or request are invalid",
            )
        try:
            response = await self.client._exchange_write(request)
        except ProviderTransportError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "provider request failed")
        status, document = response.status, response.document
        if status == 429:
            return _mutation_retry(
                operation, FailureKind.RATE_LIMIT, "provider rate limited the request", response.retry_after
            )
        if status == 408 or status >= 500:
            return _mutation_retry(
                operation,
                FailureKind.AVAILABILITY,
                "provider is temporarily unavailable",
                response.retry_after,
            )
        if status not in (200, 201, 202):
            if _definite_refusal(status, document):
                if status == 404:
                    return _mutation_failure(
                        operation,
                        NOT_FOUND,
                        Incident(),
                        FailureKind.NOT_FOUND,
                        "provider resource was not found",
                    )
                return _mutation_failure(
                    operation,
                    PROVIDER_REJECTED,
                    Incident(),
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected the request with HTTP {status}",
                )
            return _mutation_retry(operation, FailureKind.TRANSPORT, "provider write outcome is unknown")
        if response.too_large:
            return _mutation_retry(
                operation, FailureKind.RESPONSE_TOO_LARGE, "provider response exceeded the configured limit"
            )
        if document is None:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted")
        if _field(document, "error") is not None:
            return _mutation_retry(
                operation, FailureKind.PROTOCOL, "provider returned a contradictory write response"
            )
        try:
            value = _decode_incident_envelope(document)
        except ValueError:
            return _mutation_retry(
                operation, FailureKind.PROTOCOL, "provider response is incomplete or malformed"
            )
        return MutationAttempt.branch_result("updated", value, Receipt())


class CreateIncidentOperation:
    """Create an incident using a stable incident key and bounded sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the limited-send incident creation contract."""
        return CREATE_INCIDENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateIncidentInput) -> IdempotencyKey:
        """Derive the stable mutation key from the Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateIncidentInput) -> MutationAttempt[Incident]:
        """Read back earlier possible sends by stable incident key before resending."""
        operation = "createIncident"
        if not input.service_id.strip() or not input.title.strip() or not _valid_actor(input.from_user_email):
            return _mutation_failure(
                operation,
                DEFECT,
                Incident(),
                FailureKind.VALIDATION,
                "service ID, title, and actor email are required",
            )
        body = {
            "incident": {
                "type": "incident",
                "title": input.title,
                "service": {"id": input.service_id, "type": "service_reference"},
                "incident_key": str(call.idempotency_key),
            }
        }
        return await _limited_create(
            self.client,
            call,
            operation,
            "/incidents",
            body,
            input.from_user_email,
            Incident(),
            _decode_incident_envelope,
            read_back=partial(self.client._read_back_incident, call, input.service_id),
        )


class CreateIncidentNoteOperation:
    """Attach a note to an incident with a bounded number of possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the limited-send note creation contract."""
        return CREATE_INCIDENT_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateIncidentNoteInput) -> IdempotencyKey:
        """Derive the stable mutation key from the Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateIncidentNoteInput) -> MutationAttempt[IncidentNote]:
        """Validate the note and classify creation without using note text as identity."""
        operation = "createIncidentNote"
        if (
            not input.incident_id.strip()
            or not input.content.strip()
            or not _valid_actor(input.from_user_email)
        ):
            return _mutation_failure(
                operation,
                DEFECT,
                IncidentNote(),
                FailureKind.VALIDATION,
                "incident ID, note content, and actor email are required",
            )
        return await _limited_create(
            self.client,
            call,
            operation,
            f"/incidents/{_path_segment(input.incident_id)}/notes",
            {"note": {"content": input.content}},
            input.from_user_email,
            IncidentNote(),
            _note_envelope,
            has_not_found_branch=True,
        )


@dataclass(frozen=True)
class _WriteResponse:
    status: int
    retry_after: float
    document: dict[str, Any] | None
    too_large: bool = False


class _CredentialsError(ValueError):
    """A request could not be built with the connection's credentials."""


async def _limited_create(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    body: dict[str, Any],
    actor: str,
    empty: Output,
    decode: Callable[[dict[str, Any]], Output],
    has_not_found_branch: bool = False,
    read_back: Callable[[], Awaitable[Output | None]] | None = None,
) -> MutationAttempt[Output]:
    try:
        fence = Fence(call, timedelta(seconds=30), max_sends=call.max_sends)
    except ValueError:
        return _mutation_failure(
            operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "dispatch fence could not be constructed"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _mutation_retry(operation, FailureKind.AVAILABILITY, "dispatch checkpoint is unreadable")
    if decision.kind in (DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
        value = await read_back() if read_back else None
        if value is not None:
            return MutationAttempt.branch_result("created", value, Receipt())
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _unknown_create(operation, empty, False)
    prior_sends = decision.prior_send_upper_bound
    try:
        request = await client._build_request(call, "POST", path, body, actor)
    except _CredentialsError:
        if prior_sends:
            return _mutation_retry(
                operation, FailureKind.AUTHENTICATION, "credentials are unavailable for read-back or resend"
            )
        try:
            await fence.record_not_sent()
        except CheckpointError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "no-send checkpoint failed")
        return _mutation_failure(
            operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are invalid"
        )
    can_retry = prior_sends + 1 < call.max_sends or read_back is not None
    try:
        response = await fence.dispatch(partial(client._exchange_write, request))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _mutation_retry(
            operation, FailureKind.AVAILABILITY, "request was not sent before the dispatch checkpoint"
        )
    except (WriteWindowTimeoutError, ProviderTransportError):
        return _unknown_create(operation, empty, can_retry)
    status, document = response.status, response.document
    if status in (429, 503):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "retry checkpoint failed")
        kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
        return _mutation_retry(operation, kind, "provider asked to retry the request", response.retry_after)
    if status == 408 or status >= 500:
        return _unknown_create(operation, empty, can_retry)
    if status < 200 or status >= 300:
        if prior_sends or not _definite_refusal(status, document):
            return _unknown_create(operation, empty, can_retry)
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "refusal checkpoint failed")
        if status == 404 and has_not_found_branch:
            return _mutation_failure(
                operation, NOT_FOUND, empty, FailureKind.NOT_FOUND, "incident was not found"
            )
        return _mutation_failure(
            operation,
            PROVIDER_REJECTED,
            empty,
            FailureKind.PROVIDER_REJECTION,
            "provider rejected the creation",
        )
    try:
        if document is None:
            raise ValueError
        return MutationAttempt.branch_result("created", decode(document), Receipt())
    except ValueError:
        return _unknown_create(operation, empty, can_retry)


def _unknown_create(operation: str, empty: Output, can_retry: bool) -> MutationAttempt[Output]:
    if can_retry:
        return _mutation_retry(operation, FailureKind.TRANSPORT, "provider write outcome is unknown")
    return MutationAttempt.uncertain(
        empty, _failure(operation, FailureKind.TRANSPORT, "provider write may have succeeded"), Receipt()
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _mutation_failure(
    operation: str, branch: str, empty: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind, message))


def _definite_refusal(status: int, document: dict[str, Any] | None) -> bool:
    if status not in (400, 401, 403, 404, 411, 413, 414, 415, 422) or document is None:
        return False
    if any(key.casefold() in ("incident", "note") for key in document):
        return False
    error = _field(document, "error")
    message = _field(error, "message") if isinstance(error, dict) else None
    return isinstance(message, str) and bool(message.strip())


def _valid_actor(value: str) -> bool:
    if not is_header_safe_credential(value):
        return False
    return (
        re.fullmatch(
            r'[A-Za-z0-9!#$%&\x27*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&\x27*+/=?^_`{|}~-]+)*@(?:[^\s@.<>()\[\],;:"]+\.)*[^\s@.<>()\[\],;:"]+',
            value,
        )
        is not None
    )


def _path_segment(value: str) -> str:
    return quote(value, safe=":@&=+$")


def _entries(document: dict[str, Any], name: str) -> list[dict[str, Any]]:
    value = _field(document, name)
    if not isinstance(value, list) or any(
        entry is not None and not isinstance(entry, dict) for entry in value
    ):
        raise ValueError
    return [entry if entry is not None else {} for entry in value]


def _required_object(document: dict[str, Any], name: str) -> dict[str, Any]:
    entry = _field(document, name)
    if not isinstance(entry, dict) or not _string(entry, "id"):
        raise ValueError
    return entry


def _decode_note(entry: dict[str, Any]) -> IncidentNote:
    return IncidentNote(_string(entry, "id"), _string(entry, "content"), _string(entry, "created_at"))


def _note_envelope(document: dict[str, Any]) -> IncidentNote:
    return _decode_note(_required_object(document, "note"))


def _note_list(document: dict[str, Any]) -> IncidentNotes:
    return IncidentNotes(tuple(_decode_note(entry) for entry in _entries(document, "notes")))


def _decode_log(entry: dict[str, Any]) -> LogEntry:
    return LogEntry(_string(entry, "id"), _string(entry, "type"), _string(entry, "summary"))


def _log_envelope(document: dict[str, Any]) -> LogEntry:
    return _decode_log(_required_object(document, "log_entry"))


def _log_page(document: dict[str, Any]) -> LogEntryPage:
    return LogEntryPage(
        tuple(_decode_log(entry) for entry in _entries(document, "log_entries")),
        _integer(document, "limit"),
        _integer(document, "offset"),
        _boolean(document, "more"),
    )


def _user_envelope(document: dict[str, Any]) -> User:
    entry = _required_object(document, "user")
    return User(_string(entry, "id"), _string(entry, "name"), _string(entry, "email"))


def _retry_after_seconds(response: httpx.Response) -> float:
    return parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _branch(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _decode_incident_page(document: dict[str, Any]) -> IncidentPage:
    incidents = _field(document, "incidents")
    if not isinstance(incidents, list):
        raise ValueError
    return IncidentPage(
        tuple(_decode_incident(incident) for incident in incidents),
        _integer(document, "limit"),
        _integer(document, "offset"),
        _boolean(document, "more"),
    )


def _decode_incident_envelope(document: dict[str, Any]) -> Incident:
    wrapped = _field(document, "incident")
    incident = _decode_incident({} if wrapped is None else wrapped)
    if not incident.id:
        raise ValueError
    return incident


def _decode_incident(document: Any) -> Incident:
    if not isinstance(document, dict):
        raise ValueError
    return Incident(_string(document, "id"), _string(document, "title"), _string(document, "status"))


def _field(document: dict[str, Any], name: str) -> Any:
    """Match Go's case-insensitive JSON field lookup, preferring an exact key."""
    if name in document:
        return document[name]
    folded = name.casefold()
    for key, value in document.items():
        if key.casefold() == folded:
            return value
    return None


def _string(document: dict[str, Any], name: str) -> str:
    value = _field(document, name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _integer(document: dict[str, Any], name: str) -> int:
    value = _field(document, name)
    if value is None:
        return 0
    if type(value) is not int:
        raise ValueError
    return value


def _boolean(document: dict[str, Any], name: str) -> bool:
    value = _field(document, name)
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError
    return value


Config.__doc__ = "PagerDuty HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "PagerDuty REST API key, resolved anew for every provider attempt."
