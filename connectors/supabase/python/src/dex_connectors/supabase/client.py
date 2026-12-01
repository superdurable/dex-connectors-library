# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Supabase PostgREST row operations with Go-compatible branch classification."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, replace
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
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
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
    CREATE_ROW_DEFINITION,
    DELETE_ROW_DEFINITION,
    GET_ROW_DEFINITION,
    UPDATE_ROW_DEFINITION,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    SELECT_ROWS_DEFINITION as SELECT_ROWS_DEFINITION,
)
from ._generated.definitions import (
    SELECT_ROWS_OPERATION_ID as SELECT_ROWS_OPERATION_ID,
)
from ._generated.definitions import (
    SELECTED as SELECTED,
)
from ._generated.definitions import (
    UPSERT_ROWS_DEFINITION as UPSERT_ROWS_DEFINITION,
)
from ._generated.definitions import (
    UPSERT_ROWS_OPERATION_ID as UPSERT_ROWS_OPERATION_ID,
)
from ._generated.definitions import (
    UPSERTED as UPSERTED,
)
from .models import (
    CreateRowInput,
    CreateRowOutput,
    DeleteRowInput,
    DeleteRowOutput,
    GetRowInput,
    GetRowOutput,
    SelectRowsInput,
    SelectRowsOutput,
    UpdateRowInput,
    UpdateRowOutput,
    UpsertRowsInput,
    UpsertRowsOutput,
)

UPSERT_PREFERENCE = "resolution=merge-duplicates,return=representation"
_IDENTIFIER = re.compile(r"[A-Za-z0-9_-]+")
_COLUMN_LIST = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(,[A-Za-z_][A-Za-z0-9_]*)*")
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_DEFAULT_SELECT_LIMIT = 100
_MAX_SELECT_LIMIT = 1000
_MAX_UPSERT_ROWS = 100
_STATUS_KINDS = {
    401: FailureKind.AUTHENTICATION,
    403: FailureKind.AUTHORIZATION,
    400: FailureKind.VALIDATION,
    422: FailureKind.VALIDATION,
}

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A terminal or retry attempt whose empty value the calling operation supplies."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0
    status: int = 0
    refusal_body: bytes = b""

    def as_query(self, empty: Output) -> QueryAttempt[Output]:
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)

    def as_mutation(self, empty: Output) -> MutationAttempt[Output]:
        if self.is_retry:
            return MutationAttempt.retry(self.failure, self.retry_after_seconds)
        return MutationAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


class Client:
    """One redirect-safe HTTP client bound to one project's Data API, plus a call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("supabase configuration is required")
        if credentials is None:
            raise ValueError("supabase credential source is required")
        if not config.base_url:
            raise ValueError("configuration baseUrl is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("supabase timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def select_rows(self) -> SelectRowsOperation:
        """Bind the selectRows Query to this client."""
        return SelectRowsOperation(self)

    def upsert_rows(self) -> UpsertRowsOperation:
        """Bind the upsertRows Mutation to this client."""
        return UpsertRowsOperation(self)

    def get_row(self) -> GetRowOperation:
        """Bind the equality lookup."""
        return GetRowOperation(self)

    def create_row(self) -> CreateRowOperation:
        """Bind the fenced insert."""
        return CreateRowOperation(self)

    def update_row(self) -> UpdateRowOperation:
        """Bind the absolute update."""
        return UpdateRowOperation(self)

    def delete_row(self) -> DeleteRowOperation:
        """Bind the filtered delete."""
        return DeleteRowOperation(self)

    async def _dispatch_insert(self, call: Call, table: str, body: bytes, _deadline: datetime) -> Any:
        return await self.send(call, "createRow", "POST", "/" + table, {}, body, (201,))

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def send(
        self,
        call: Call,
        operation: str,
        method: str,
        path: str,
        query: dict[str, str],
        body: bytes | None,
        success_statuses: tuple[int, ...],
    ) -> Any:
        """Send one request and classify it exactly like the Go send helper.

        Returns the decoded JSON document on success, or an _Outcome.
        """
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if not _is_terminal_credential_error(error):
                return _outcome(
                    "",
                    operation,
                    FailureKind.AVAILABILITY,
                    "connection credentials are temporarily unavailable; nothing was sent",
                    is_retry=True,
                )
            return _outcome(
                DEFECT, operation, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        token = credentials.api_key.reveal()
        if not token or not is_header_safe_credential(token):
            return _outcome(DEFECT, operation, FailureKind.AUTHENTICATION, "connection credential is invalid")
        address = self.base_url + path
        if query:
            address += "?" + urlencode(sorted(query.items()))
        headers = {"Accept": "application/json", "User-Agent": "superdurable-supabase/0.1", "apikey": token}
        if operation == "createRow" or method in ("PATCH", "DELETE"):
            headers["Prefer"] = "return=representation"
        elif method == "POST":
            headers["Prefer"] = UPSERT_PREFERENCE
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(method, address, content=body, headers=headers)
        except (httpx.HTTPError, ValueError):
            return _outcome(DEFECT, operation, FailureKind.LOCAL_DEFECT, "request could not be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _outcome("", operation, FailureKind.AVAILABILITY, "provider request failed", is_retry=True)
        try:
            status = response.status_code
            if status in (408, 429) or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                return replace(
                    _outcome("", operation, kind, "provider is temporarily unavailable", True, retry_after),
                    status=status,
                )
            if status not in success_statuses:
                kind = _STATUS_KINDS.get(status, FailureKind.PROVIDER_REJECTION)
                rejected = _outcome(
                    PROVIDER_REJECTED, operation, kind, f"provider rejected the request with HTTP {status}"
                )
                refusal_body = b""
                if operation in _ROW_WRITES:
                    try:
                        refusal_body = await read_bounded_body(response, self.max_response_bytes)
                    except (BodyTooLargeError, ProviderTransportError):
                        return _outcome(
                            "",
                            operation,
                            FailureKind.PROTOCOL,
                            "provider rejection body could not be read",
                            is_retry=True,
                        )
                return replace(rejected, status=status, refusal_body=refusal_body)
            try:
                response_body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _outcome(
                    INVALID_RESPONSE,
                    operation,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _outcome(
                    "",
                    operation,
                    FailureKind.AVAILABILITY,
                    "provider response was interrupted",
                    is_retry=True,
                )
            try:
                return json.loads(response_body)
            except (ValueError, UnicodeDecodeError):
                return _outcome(
                    INVALID_RESPONSE, operation, FailureKind.PROTOCOL, "provider returned malformed JSON"
                )
        finally:
            await response.aclose()


class SelectRowsOperation:
    """Select a bounded page of table rows through PostgREST."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Supabase client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return SELECT_ROWS_DEFINITION

    async def invoke(self, call: Call, input: SelectRowsInput) -> QueryAttempt[SelectRowsOutput]:
        """Validate, read once, then select a branch or safe retry."""
        operation = SELECT_ROWS_OPERATION_ID
        query = _encode_select_rows_query(input)
        if isinstance(query, str):
            return _query_failed(DEFECT, FailureKind.VALIDATION, query)
        response = await self.client.send(call, operation, "GET", "/" + input.table, query, None, (200,))
        if isinstance(response, _Outcome):
            return response.as_query(SelectRowsOutput())
        if not isinstance(response, list):
            return _query_failed(
                INVALID_RESPONSE, FailureKind.PROTOCOL, "provider returned an incomplete response"
            )
        return QueryAttempt.branch_result(SELECTED, SelectRowsOutput(response), Receipt())


class UpsertRowsOperation:
    """Upsert rows with a declared unique conflict key and merge duplicates."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Supabase client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return UPSERT_ROWS_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpsertRowsInput) -> IdempotencyKey:
        """Use the stable Dex call identity; the provider write is an upsert by a unique conflict key."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpsertRowsInput) -> MutationAttempt[UpsertRowsOutput]:
        """Validate, upsert once, then select a branch or safe retry."""
        operation = UPSERT_ROWS_OPERATION_ID
        body = _encode_upsert_rows_body(input)
        if isinstance(body, str):
            return _mutation_failed(DEFECT, FailureKind.VALIDATION, body)
        response = await self.client.send(
            call, operation, "POST", "/" + input.table, {"on_conflict": input.on_conflict}, body, (201, 200)
        )
        if isinstance(response, _Outcome):
            # A repeated upsert merges the same rows by their conflict key, so an unknown outcome retries.
            if response.branch == INVALID_RESPONSE or (
                response.branch == PROVIDER_REJECTED
                and response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422)
            ):
                return MutationAttempt.retry(response.failure)
            return response.as_mutation(UpsertRowsOutput())
        if not isinstance(response, list):
            return MutationAttempt.retry(
                Failure(
                    FailureKind.PROTOCOL, CONNECTOR_ID, operation, "provider returned an incomplete response"
                )
            )
        return MutationAttempt.branch_result(UPSERTED, UpsertRowsOutput(response), Receipt())


def _encode_select_rows_query(input: SelectRowsInput) -> dict[str, str] | str:
    if (
        not isinstance(input, SelectRowsInput)
        or not _is_identifier(input.table)
        or type(input.limit) is not int
        or type(input.offset) is not int
        or not 0 <= input.limit <= _MAX_SELECT_LIMIT
        or input.offset < 0
    ):
        return "invalid table, limit, or offset"
    if input.columns and not _is_column_list(input.columns):
        return "columns must be comma-separated identifiers"
    query = {"select": input.columns or "*", "limit": str(input.limit or _DEFAULT_SELECT_LIMIT)}
    if input.offset > 0:
        query["offset"] = str(input.offset)
    return query


def _encode_upsert_rows_body(input: UpsertRowsInput) -> bytes | str:
    if (
        not isinstance(input, UpsertRowsInput)
        or not _is_identifier(input.table)
        or not _is_column_list(input.on_conflict)
        or not 1 <= len(input.rows) <= _MAX_UPSERT_ROWS
    ):
        return "table, unique onConflict, and 1 through 100 rows are required"
    conflict_columns = input.on_conflict.split(",")
    seen_keys: set[str] = set()
    for row in input.rows:
        if not isinstance(row, dict) or not row:
            return "rows must not be empty"
        if any(row.get(column) is None for column in conflict_columns):
            return "every row must contain non-null onConflict columns"
        try:
            key = _dump_json([_as_go_number(row[column]) for column in conflict_columns])
        except (TypeError, ValueError):
            return "onConflict values must be JSON serializable"
        if key in seen_keys:
            return "rows contain duplicate onConflict values"
        seen_keys.add(key)
    try:
        return _dump_json(list(input.rows)).encode()
    except (TypeError, ValueError):
        return "rows must be JSON serializable"


def _as_go_number(value: object) -> object:
    """Compare conflict keys as Go does, where every JSON number is a float64."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        return value
    return float(value)


def _dump_json(value: object) -> str:
    """Encode like Go json.Marshal of decoded JSON: sorted object keys and no NaN or Infinity."""
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False)


def _is_identifier(value: object) -> bool:
    return isinstance(value, str) and _IDENTIFIER.fullmatch(value) is not None


def _is_column_list(value: object) -> bool:
    return isinstance(value, str) and _COLUMN_LIST.fullmatch(value) is not None


def _is_terminal_credential_error(error: Exception) -> bool:
    """Report a credential failure that no later attempt resolves without a person."""
    # The generated connection module imports this module, so its predicate loads lazily.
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


def _outcome(
    branch: str,
    operation: str,
    kind: FailureKind,
    message: str,
    is_retry: bool = False,
    retry_after_seconds: float = 0,
) -> _Outcome:
    return _Outcome(branch, Failure(kind, CONNECTOR_ID, operation, message), is_retry, retry_after_seconds)


def _query_failed(branch: str, kind: FailureKind, message: str) -> QueryAttempt[SelectRowsOutput]:
    return QueryAttempt.branch_result(
        branch, SelectRowsOutput(), Receipt(), Failure(kind, CONNECTOR_ID, SELECT_ROWS_OPERATION_ID, message)
    )


def _mutation_failed(branch: str, kind: FailureKind, message: str) -> MutationAttempt[UpsertRowsOutput]:
    return MutationAttempt.branch_result(
        branch, UpsertRowsOutput(), Receipt(), Failure(kind, CONNECTOR_ID, UPSERT_ROWS_OPERATION_ID, message)
    )


Config.__doc__ = "Supabase Data API URL and HTTP settings; zero timeout or size limit uses manifest defaults."
Credentials.__doc__ = "Supabase server-side API key, resolved anew for every provider attempt."


class GetRowOperation:
    """Read at most one row by a column equality filter."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated query contract."""
        return GET_ROW_DEFINITION

    async def invoke(self, call: Call, input: GetRowInput) -> QueryAttempt[GetRowOutput]:
        """Read a matching row or classify the missing and malformed results."""
        operation = "getRow"
        filter_query = _row_filter(input.table, input.column, input.value)
        if filter_query is None:
            return _outcome(DEFECT, operation, FailureKind.VALIDATION, _INVALID_FILTER).as_query(
                GetRowOutput()
            )
        response = await _read_row(self.client, call, operation, input.table, filter_query)
        if isinstance(response, _Outcome):
            return response.as_query(GetRowOutput())
        if response is None:
            return _outcome("notFound", operation, FailureKind.NOT_FOUND, "row was not found").as_query(
                GetRowOutput()
            )
        return QueryAttempt.branch_result("found", GetRowOutput(response), Receipt())


class UpdateRowOperation:
    """Replace named columns on rows matching a required equality filter."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated absolute update contract."""
        return UPDATE_ROW_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateRowInput) -> IdempotencyKey:
        """Use the stable Dex call ID for the replacement."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateRowInput) -> MutationAttempt[UpdateRowOutput]:
        """Update matching rows and retry unknown write outcomes."""
        operation = "updateRow"
        filter_query = _row_filter(input.table, input.column, input.value)
        if filter_query is None or not isinstance(input.values, dict) or not input.values:
            return _outcome(
                DEFECT,
                operation,
                FailureKind.VALIDATION,
                "table, filter, and replacement values are required",
            ).as_mutation(UpdateRowOutput())
        body = _encode_row_values(input.values)
        if body is None:
            return _outcome(
                DEFECT, operation, FailureKind.VALIDATION, "replacement columns or values are invalid"
            ).as_mutation(UpdateRowOutput())
        response = await self.client.send(
            call, operation, "PATCH", "/" + input.table, filter_query, body, (200,)
        )
        if isinstance(response, _Outcome):
            return _row_write_failure(response, UpdateRowOutput())
        if not isinstance(response, list):
            return MutationAttempt.retry(
                _outcome(
                    "", operation, FailureKind.PROTOCOL, "provider returned an invalid row array"
                ).failure
            )
        return MutationAttempt.branch_result("updated", UpdateRowOutput(response), Receipt())


class DeleteRowOperation:
    """Delete rows by a required equality filter."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated delete contract."""
        return DELETE_ROW_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteRowInput) -> IdempotencyKey:
        """Use the stable Dex call ID for the repeat-safe delete."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteRowInput) -> MutationAttempt[DeleteRowOutput]:
        """Delete matching rows and accept an empty result on a repeated call."""
        operation = "deleteRow"
        filter_query = _row_filter(input.table, input.column, input.value)
        if filter_query is None:
            return _outcome(DEFECT, operation, FailureKind.VALIDATION, _INVALID_FILTER).as_mutation(
                DeleteRowOutput()
            )
        response = await self.client.send(
            call, operation, "DELETE", "/" + input.table, filter_query, None, (200,)
        )
        if isinstance(response, _Outcome):
            return _row_write_failure(response, DeleteRowOutput())
        if not isinstance(response, list):
            return MutationAttempt.retry(
                _outcome(
                    "", operation, FailureKind.PROTOCOL, "provider returned an invalid row array"
                ).failure
            )
        return MutationAttempt.branch_result("deleted", DeleteRowOutput(response), Receipt())


class CreateRowOperation:
    """Insert a row with a durable send cap and read-back by a unique marker."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated fenced insert contract."""
        return CREATE_ROW_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateRowInput) -> IdempotencyKey:
        """Identify the Dex call for checkpointing across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateRowInput) -> MutationAttempt[CreateRowOutput]:
        """Insert once per attempt and reconcile an earlier send before resending."""
        operation = "createRow"
        filter_query = _row_filter(input.table, input.unique_column, input.unique_value)
        if filter_query is None or not isinstance(input.values, dict) or not input.values:
            return _create_defect(
                FailureKind.VALIDATION, "table, unique column, unique value, and row values are required"
            )
        if input.values.get(input.unique_column) != input.unique_value:
            return _create_defect(FailureKind.VALIDATION, "row must contain the unique string value")
        body = _encode_row_values(input.values)
        if body is None:
            return _create_defect(FailureKind.VALIDATION, "row columns or values are invalid")
        try:
            fence = Fence(
                call, CREATE_ROW_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _create_defect(FailureKind.LOCAL_DEFECT, "insert checkpoint is unavailable")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _create_retry("insert checkpoint is unavailable")
        if decision.kind != DecisionKind.SEND_ALLOWED:
            matched = await _read_row(self.client, call, operation, input.table, filter_query)
            if isinstance(matched, dict) and not _matches_insert(matched, body):
                matched = _outcome(
                    "", operation, FailureKind.PROTOCOL, "unique-key row does not match this insert"
                )
            if isinstance(matched, _Outcome):
                if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                    return _create_uncertain("insert could not be confirmed")
                return MutationAttempt.retry(matched.failure)
            if matched is not None:
                return MutationAttempt.branch_result("created", CreateRowOutput(matched), Receipt())
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return _create_uncertain("insert outcome is unknown after the send limit")
        try:
            response = await fence.dispatch(partial(self.client._dispatch_insert, call, input.table, body))
        except (CheckpointError, InsufficientAttemptTimeError):
            return _create_retry("insert was not dispatched")
        except TimeoutError:
            return _create_retry("insert outcome is unknown")
        if isinstance(response, _Outcome):
            if response.status in (429, 503):
                try:
                    await fence.record_can_resend()
                except CheckpointError:
                    return _create_retry("retry checkpoint is unavailable")
                return MutationAttempt.retry(response.failure, response.retry_after_seconds)
            if response.is_retry:
                return _create_retry("insert outcome is unknown")
            if (
                response.branch == PROVIDER_REJECTED
                and decision.prior_send_upper_bound == 0
                and _is_definite_row_refusal(response)
            ):
                try:
                    await fence.record_can_resend()
                except CheckpointError:
                    # The preceding claim stays durable if the resend checkpoint fails.
                    pass
                return response.as_mutation(CreateRowOutput())
            return _create_retry("insert response could not be confirmed")
        if not isinstance(response, list) or len(response) != 1:
            return _create_retry("insert response did not contain one row")
        return MutationAttempt.branch_result("created", CreateRowOutput(response[0]), Receipt())


_INVALID_FILTER = "table, filter column, and nonempty value are required"
_RESERVED_FILTERS = frozenset({"select", "columns", "on_conflict", "order", "limit", "offset", "and", "or"})
_ROW_WRITES = frozenset({"createRow", "updateRow", "deleteRow"})
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _row_filter(table: str, column: str, value: str) -> dict[str, str] | None:
    if (
        not _is_identifier(table)
        or not _is_identifier(column)
        or column in _RESERVED_FILTERS
        or not value.strip()
    ):
        return None
    return {column: "eq." + value}


def _encode_row_values(values: dict[str, Any]) -> bytes | None:
    if any(not _is_identifier(column) for column in values):
        return None
    try:
        return _dump_json(values).encode()
    except (TypeError, ValueError):
        return None


async def _read_row(
    client: Client, call: Call, operation: str, table: str, filter_query: dict[str, str]
) -> dict[str, Any] | _Outcome | None:
    response = await client.send(
        call, operation, "GET", "/" + table, {**filter_query, "select": "*", "limit": "1"}, None, (200,)
    )
    if isinstance(response, _Outcome):
        return response
    if not isinstance(response, list) or len(response) > 1:
        return _outcome(
            INVALID_RESPONSE, operation, FailureKind.PROTOCOL, "provider returned an invalid row array"
        )
    if not response:
        return None
    if not isinstance(response[0], dict):
        return _outcome(INVALID_RESPONSE, operation, FailureKind.PROTOCOL, "provider returned an invalid row")
    return response[0]


def _matches_insert(actual: dict[str, Any], expected_body: bytes) -> bool:
    expected = json.loads(expected_body)

    def go_value(value: Any) -> str:
        return json.dumps(
            json.loads(_dump_json(value), parse_int=float),
            sort_keys=True,
            separators=(",", ":"),
        )

    return all(go_value(actual.get(column)) == go_value(value) for column, value in expected.items())


def _is_definite_row_refusal(response: _Outcome) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    try:
        body = json.loads(response.refusal_body)
    except ValueError:
        return False
    return (
        isinstance(body, dict)
        and isinstance(body.get("code"), str)
        and bool(body["code"])
        and isinstance(body.get("message"), str)
        and bool(body["message"])
        and "data" not in body
    )


def _row_write_failure(response: _Outcome, empty: Output) -> MutationAttempt[Output]:
    if response.branch == INVALID_RESPONSE or (
        response.branch == PROVIDER_REJECTED and not _is_definite_row_refusal(response)
    ):
        return MutationAttempt.retry(response.failure, response.retry_after_seconds)
    return response.as_mutation(empty)


def _create_defect(kind: FailureKind, message: str) -> MutationAttempt[CreateRowOutput]:
    return _outcome(DEFECT, "createRow", kind, message).as_mutation(CreateRowOutput())


def _create_retry(message: str) -> MutationAttempt[CreateRowOutput]:
    return MutationAttempt.retry(_outcome("", "createRow", FailureKind.AVAILABILITY, message).failure)


def _create_uncertain(message: str) -> MutationAttempt[CreateRowOutput]:
    return MutationAttempt.uncertain(
        CreateRowOutput(), _outcome("", "createRow", FailureKind.AVAILABILITY, message).failure, Receipt()
    )
