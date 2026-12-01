# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Signed Amazon Redshift Data API operations with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeGuard, TypeVar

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
    CANCEL_STATEMENT_DEFINITION,
    DESCRIBE_STATEMENT_DEFINITION,
    EXECUTE_STATEMENT_DEFINITION,
    GET_STATEMENT_RESULT_DEFINITION,
    LIST_STATEMENTS_DEFINITION,
)
from .models import (
    CancelStatementInput,
    DescribeStatementInput,
    ExecuteStatementInput,
    GetStatementResultInput,
    ListStatementsInput,
    StatementCancellation,
    StatementIdentity,
    StatementPage,
    StatementResultPage,
    StatementStatus,
)
from .sigv4 import sign_headers

_STATEMENT_ID = re.compile(r"^[a-z0-9]{8}(?:-[a-z0-9]{4}){3}-[a-z0-9]{12}(?::[0-9]{1,2})?$")
_REGION = re.compile(r"^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or local failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-redshift", "getStatementResult", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[StatementResultPage]:
    return QueryAttempt.branch_result(branch, StatementResultPage(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[StatementResultPage]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve AWS credentials and sign each Redshift Data API request."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Redshift configuration and credential source are required")
        if (
            not _REGION.fullmatch(config.region)
            or config.timeout_seconds <= 0
            or config.max_response_bytes < 1
        ):
            raise ValueError("Redshift Region or request limits are invalid")
        endpoint = config.endpoint or f"https://redshift-data.{config.region}.amazonaws.com"
        self.endpoint = validate_base_url(endpoint).rstrip("/")
        self.region = config.region
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self.now = now or (lambda: datetime.now(UTC))

    def get_statement_result(self) -> GetStatementResultOperation:
        """Bind the getStatementResult Query to this client."""
        return GetStatementResultOperation(self)

    def execute_statement(self) -> ExecuteStatementOperation:
        """Bind the idempotent submission Mutation."""
        return ExecuteStatementOperation(self)

    def describe_statement(self) -> DescribeStatementOperation:
        """Bind the statement status Query."""
        return DescribeStatementOperation(self)

    def list_statements(self) -> ListStatementsOperation:
        """Bind the bounded statement listing Query."""
        return ListStatementsOperation(self)

    def cancel_statement(self) -> CancelStatementOperation:
        """Bind the repeat-safe cancellation Mutation."""
        return CancelStatementOperation(self)

    async def aclose(self) -> None:
        """Close an owned transport after Worker shutdown."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _send(self, call: Call, operation: str, body: bytes) -> _Exchange:
        try:
            credentials = await self.credentials.resolve(call)
            access_key = credentials.access_key_id.reveal()
            secret_key = credentials.secret_access_key.reveal()
            session_token = credentials.session_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not all((is_header_safe_credential(access_key), is_header_safe_credential(secret_key))) or (
            session_token and not is_header_safe_credential(session_token)
        ):
            return _Exchange(error="credential")
        url = self.endpoint + "/"
        headers = sign_headers(
            method="POST",
            url=url,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "X-Amz-Target": f"RedshiftData.{operation}",
            },
            body=body,
            access_key_id=access_key,
            secret_access_key=secret_key,
            session_token=session_token,
            region=self.region,
            service="redshift-data",
            signing_time=self.now(),
        )
        try:
            request = self.http_client.build_request("POST", url, headers=headers, content=body)
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), self.now())
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            if any(secret.encode() in body for secret in (access_key, secret_key, session_token) if secret):
                return _Exchange(status=response.status_code, retry_after=retry_after, error="credential")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetStatementResultOperation:
    """Fetch one cached SQL result page by statement UUID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_STATEMENT_RESULT_DEFINITION

    async def invoke(self, call: Call, input: GetStatementResultInput) -> QueryAttempt[StatementResultPage]:
        """Classify signed provider outcomes and bounded JSON result pages."""
        if (
            not isinstance(input, GetStatementResultInput)
            or not isinstance(input.statement_id, str)
            or not _STATEMENT_ID.fullmatch(input.statement_id)
            or not isinstance(input.next_token, str)
            or len(input.next_token) > 4096
            or any(character in input.next_token for character in "\x00\r\n")
        ):
            return _branch("defect", FailureKind.VALIDATION, "Redshift statement ID or page token is invalid")
        payload: dict[str, str] = {"Id": input.statement_id}
        if input.next_token:
            payload["NextToken"] = input.next_token
        body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
        exchange = await self.client._send(call, "GetStatementResult", body)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Redshift credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Redshift request failed")
        if exchange.status == 429 or (exchange.status != 200 and _is_throttled(exchange.body)):
            return _retry(FailureKind.RATE_LIMIT, "Redshift rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Redshift is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404 or (
            exchange.status == 400 and _has_error_code(exchange.body, "ResourceNotFoundException")
        ):
            return QueryAttempt.branch_result("missing", StatementResultPage(), Receipt())
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Redshift rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Redshift response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Redshift response was interrupted")
        try:
            document = json.loads(exchange.body)
        except (ValueError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Redshift returned invalid result JSON")
        if not isinstance(document, dict):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Redshift returned invalid result JSON")
        records = document.get("Records")
        next_token = document.get("NextToken", "")
        total_num_rows = document.get("TotalNumRows", 0)
        if (
            not isinstance(records, list)
            or not isinstance(next_token, str)
            or not isinstance(total_num_rows, int)
            or isinstance(total_num_rows, bool)
            or total_num_rows < 0
            or any(
                not isinstance(row, list)
                or any(not isinstance(field, dict) or len(field) != 1 for field in row)
                for row in records
            )
        ):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Redshift returned invalid result JSON")
        return QueryAttempt.branch_result(
            "fetched", StatementResultPage(tuple(records), next_token, total_num_rows), Receipt()
        )


def _has_error_code(body: bytes, expected: str) -> bool:
    try:
        document = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return False
    raw_code = document.get("__type", "") if isinstance(document, dict) else ""
    return isinstance(raw_code, str) and raw_code.rsplit("#", 1)[-1] == expected


def _is_throttled(body: bytes) -> bool:
    return any(
        _has_error_code(body, code)
        for code in (
            "ThrottlingException",
            "ActiveStatementsExceededException",
            "ActiveSessionsExceededException",
        )
    )


class ExecuteStatementOperation:
    """Submit SQL to a serverless workgroup with a stable provider token."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated submission contract."""
        return EXECUTE_STATEMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ExecuteStatementInput) -> IdempotencyKey:
        """Use the stable Dex call ID to deduplicate submissions."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: ExecuteStatementInput) -> MutationAttempt[StatementIdentity]:
        """Submit one statement and retry unknown outcomes with the same token."""
        operation = "executeStatement"
        empty = StatementIdentity()
        if (
            not _WORKGROUP_NAME.fullmatch(input.workgroup_name)
            or not input.database.strip()
            or len(input.database.encode()) > 127
            or not input.sql.strip()
            or len(input.sql.encode()) > 200 * 1024
            or not call.idempotency_key
        ):
            return _defect(operation, "Redshift execution input is invalid").mutation(empty)
        body = _encode_request(
            {
                "ClientToken": str(call.idempotency_key),
                "WorkgroupName": input.workgroup_name,
                "Database": input.database,
                "Sql": input.sql,
                "ResultFormat": "JSON",
            }
        )
        reply = await self.client._send(call, "ExecuteStatement", body)
        rejected = _classify_response(reply, operation, call)
        if rejected:
            return rejected.mutation(empty)
        result = _decode_object(reply.body)
        if not result or not _is_statement_id(result.get("Id")):
            return _operation_retry(operation, FailureKind.PROTOCOL, "Redshift returned invalid statement ID")
        return MutationAttempt.branch_result("submitted", StatementIdentity(result["Id"]), Receipt())


class DescribeStatementOperation:
    """Read one statement's status without returning its SQL."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated status query contract."""
        return DESCRIBE_STATEMENT_DEFINITION

    async def invoke(self, call: Call, input: DescribeStatementInput) -> QueryAttempt[StatementStatus]:
        """Validate the returned ID and status before selecting the described branch."""
        operation = "describeStatement"
        empty = StatementStatus()
        if not _is_statement_id(input.statement_id):
            return _defect(operation, "Redshift statement ID is invalid").query(empty)
        reply = await self.client._send(
            call, "DescribeStatement", _encode_request({"Id": input.statement_id})
        )
        rejected = _classify_response(reply, operation)
        if rejected:
            return rejected.query(empty)
        result = _decode_object(reply.body) or {}
        status = result.get("Status")
        has_result_set = result.get("HasResultSet")
        if has_result_set is None:
            has_result_set = False
        if (
            result.get("Id") != input.statement_id
            or not _is_statement_status(status)
            or type(has_result_set) is not bool
        ):
            return _invalid_response(operation, "Redshift returned invalid statement status").query(empty)
        return QueryAttempt.branch_result(
            "described", StatementStatus(input.statement_id, status, has_result_set), Receipt()
        )


class ListStatementsOperation:
    """Read a bounded page of recent statement IDs and statuses."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated list query contract."""
        return LIST_STATEMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListStatementsInput) -> QueryAttempt[StatementPage]:
        """List one page with the requested limit and continuation."""
        operation = "listStatements"
        empty = StatementPage()
        if (
            type(input.max_results) is not int
            or not 0 <= input.max_results <= 100
            or len(input.next_token.encode()) > 4096
            or any(character in input.next_token for character in "\x00\r\n")
        ):
            return _defect(operation, "Redshift list input is invalid").query(empty)
        fields: dict[str, str | int] = {}
        if input.max_results:
            fields["MaxResults"] = input.max_results
        if input.next_token:
            fields["NextToken"] = input.next_token
        reply = await self.client._send(call, "ListStatements", _encode_request(fields))
        rejected = _classify_response(reply, operation)
        if rejected:
            return rejected.query(empty)
        result = _decode_object(reply.body) or {}
        statements = result.get("Statements")
        token = result.get("NextToken")
        if token is None:
            token = ""
        if (
            not isinstance(statements, list)
            or len(statements) > 100
            or not isinstance(token, str)
            or len(token.encode()) > 4096
        ):
            return _invalid_response(operation, "Redshift returned invalid statement page").query(empty)
        rows = []
        for statement in statements:
            if (
                not isinstance(statement, dict)
                or not _is_statement_id(statement.get("Id"))
                or not _is_statement_status(statement.get("Status"))
            ):
                return _invalid_response(operation, "Redshift returned invalid statement identity").query(
                    empty
                )
            rows.append(StatementStatus(statement["Id"], statement["Status"]))
        return QueryAttempt.branch_result("listed", StatementPage(tuple(rows), token), Receipt())


class CancelStatementOperation:
    """Cancel a statement and read its status if Redshift did not acknowledge cancellation."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated cancellation contract."""
        return CANCEL_STATEMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CancelStatementInput) -> IdempotencyKey:
        """Identify one repeat-safe Dex cancellation call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CancelStatementInput) -> MutationAttempt[StatementCancellation]:
        """Confirm cancellation or classify an already terminal statement."""
        operation = "cancelStatement"
        empty = StatementCancellation()
        if not _is_statement_id(input.statement_id):
            return _defect(operation, "Redshift statement ID is invalid").mutation(empty)
        body = _encode_request({"Id": input.statement_id})
        reply = await self.client._send(call, "CancelStatement", body)
        rejected = _classify_response(reply, operation, call)
        if rejected:
            return rejected.mutation(empty)
        result = _decode_object(reply.body) or {}
        canceled = result.get("Status")
        if type(canceled) is not bool:
            return _operation_retry(
                operation, FailureKind.PROTOCOL, "Redshift returned invalid cancellation status"
            )
        if canceled:
            return MutationAttempt.branch_result("canceled", StatementCancellation(True), Receipt())
        confirmation = await self.client._send(call, "DescribeStatement", body)
        if confirmation.error or confirmation.status != 200:
            return _operation_retry(
                operation,
                FailureKind.AVAILABILITY,
                "Redshift cancellation could not be confirmed",
                confirmation.retry_after,
            )
        status = (_decode_object(confirmation.body) or {}).get("Status")
        if not _is_statement_status(status):
            return _operation_retry(
                operation, FailureKind.PROTOCOL, "Redshift cancellation status is unknown"
            )
        if status == "ABORTED":
            return MutationAttempt.branch_result("canceled", StatementCancellation(True), Receipt())
        if status in ("FINISHED", "FAILED"):
            return MutationAttempt.branch_result("notCanceled", empty, Receipt())
        return _operation_retry(operation, FailureKind.AVAILABILITY, "Redshift statement is still running")


_Output = TypeVar("_Output")
_WORKGROUP_NAME = re.compile(r"[a-z0-9-]{3,63}")
_STATUSES = frozenset({"SUBMITTED", "PICKED", "STARTED", "FINISHED", "ABORTED", "FAILED"})
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


@dataclass(frozen=True, slots=True)
class _ClassifiedResponse:
    branch: str
    failure: Failure | None
    delay: float = 0

    def query(self, empty: _Output) -> QueryAttempt[_Output]:
        if self.branch:
            return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)
        assert self.failure is not None
        return QueryAttempt.retry(self.failure, self.delay)

    def mutation(self, empty: _Output) -> MutationAttempt[_Output]:
        if self.branch:
            return MutationAttempt.branch_result(self.branch, empty, Receipt(), self.failure)
        assert self.failure is not None
        return MutationAttempt.retry(self.failure, self.delay)


def _classify_response(
    reply: _Exchange, operation: str, mutation_call: Call | None = None
) -> _ClassifiedResponse | None:
    if reply.error == "credential":
        return _defect(operation, "Redshift credentials are unavailable", FailureKind.AUTHENTICATION)
    if reply.error == "request":
        return _retry_response(operation, FailureKind.TRANSPORT, "Redshift request failed")
    if reply.status == 429 or _is_throttled(reply.body):
        return _retry_response(
            operation, FailureKind.RATE_LIMIT, "Redshift rate limited the request", reply.retry_after
        )
    if reply.status == 408 or reply.status >= 500:
        return _retry_response(
            operation, FailureKind.AVAILABILITY, "Redshift is temporarily unavailable", reply.retry_after
        )
    if reply.status != 200:
        definite = mutation_call is None or _is_definite_refusal(mutation_call, reply)
        missing = reply.status == 404 or (
            reply.status == 400 and _has_error_code(reply.body, "ResourceNotFoundException")
        )
        if definite and missing and operation in ("describeStatement", "cancelStatement"):
            return _ClassifiedResponse("missing", None)
        if definite:
            return _ClassifiedResponse(
                "providerRejected",
                _operation_failure(
                    operation, FailureKind.PROVIDER_REJECTION, f"Redshift rejected HTTP {reply.status}"
                ),
            )
        return _retry_response(operation, FailureKind.TRANSPORT, "Redshift write outcome is unknown")
    if reply.error == "too_large":
        message = "Redshift response exceeded the configured limit"
        if mutation_call is not None:
            return _retry_response(operation, FailureKind.RESPONSE_TOO_LARGE, message)
        return _ClassifiedResponse(
            "invalidResponse", _operation_failure(operation, FailureKind.RESPONSE_TOO_LARGE, message)
        )
    if reply.error:
        return _retry_response(operation, FailureKind.TRANSPORT, "Redshift response was interrupted")
    return None


def _is_definite_refusal(call: Call, reply: _Exchange) -> bool:
    if (call.context is not None and call.context.attempt > 1) or reply.status not in _REFUSAL_STATUSES:
        return False
    body = _decode_object(reply.body)
    if body is None:
        return False
    fields = {key.lower(): value for key, value in body.items()}
    return (
        isinstance(fields.get("message"), str)
        and bool(fields["message"])
        and fields.get("id") in (None, "")
        and fields.get("status") is None
    )


def _is_statement_id(value: object) -> bool:
    return isinstance(value, str) and _STATEMENT_ID.fullmatch(value) is not None


def _is_statement_status(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and value in _STATUSES


def _decode_object(body: bytes) -> dict[str, Any] | None:
    try:
        decoded = json.loads(body)
    except ValueError:
        return None
    return decoded if isinstance(decoded, dict) else None


def _encode_request(fields: dict[str, str | int]) -> bytes:
    return (
        json.dumps(fields, ensure_ascii=False, separators=(",", ":"))
        .translate({ord(character): f"\\u{ord(character):04x}" for character in "<>&\u2028\u2029"})
        .encode()
    )


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-redshift", operation, message)


def _defect(operation: str, message: str, kind: FailureKind = FailureKind.VALIDATION) -> _ClassifiedResponse:
    return _ClassifiedResponse("defect", _operation_failure(operation, kind, message))


def _invalid_response(operation: str, message: str) -> _ClassifiedResponse:
    return _ClassifiedResponse(
        "invalidResponse", _operation_failure(operation, FailureKind.PROTOCOL, message)
    )


def _retry_response(operation: str, kind: FailureKind, message: str, delay: float = 0) -> _ClassifiedResponse:
    return _ClassifiedResponse("", _operation_failure(operation, kind, message), delay)


def _operation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[_Output]:
    return MutationAttempt.retry(_operation_failure(operation, kind, message), delay)
