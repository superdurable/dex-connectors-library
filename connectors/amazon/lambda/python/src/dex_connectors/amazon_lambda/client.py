# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Signed Amazon Lambda function operations with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote, urlencode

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
    DELETE_FUNCTION_DEFINITION,
    GET_FUNCTION_DEFINITION,
    LIST_FUNCTIONS_DEFINITION,
    UPDATE_FUNCTION_DESCRIPTION_DEFINITION,
)
from .models import (
    DeleteFunctionInput,
    FunctionDetails,
    FunctionPage,
    FunctionWriteResult,
    GetFunctionInput,
    ListFunctionsInput,
    UpdateFunctionDescriptionInput,
)
from .sigv4 import sign_headers

_FUNCTION_NAME = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_REGION = re.compile(r"^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or local failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-lambda", "getFunction", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[FunctionDetails]:
    return QueryAttempt.branch_result(branch, FunctionDetails(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[FunctionDetails]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve AWS credentials and sign each Lambda request."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Lambda configuration and credential source are required")
        if (
            not _REGION.fullmatch(config.region)
            or config.timeout_seconds <= 0
            or config.max_response_bytes < 1
        ):
            raise ValueError("Lambda Region or request limits are invalid")
        endpoint = config.endpoint or f"https://lambda.{config.region}.amazonaws.com"
        self.endpoint = validate_base_url(endpoint).rstrip("/")
        self.region = config.region
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self.now = now or (lambda: datetime.now(UTC))

    def get_function(self) -> GetFunctionOperation:
        """Bind the getFunction Query to this client."""
        return GetFunctionOperation(self)

    def list_functions(self) -> ListFunctionsOperation:
        """Bind the ListFunctions operation."""
        return ListFunctionsOperation(self)

    def update_function_description(self) -> UpdateFunctionDescriptionOperation:
        """Bind the UpdateFunctionDescription operation."""
        return UpdateFunctionDescriptionOperation(self)

    def delete_function(self) -> DeleteFunctionOperation:
        """Bind the DeleteFunction operation."""
        return DeleteFunctionOperation(self)

    async def aclose(self) -> None:
        """Close an owned transport after Worker shutdown."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _send(self, call: Call, method: str, path: str, payload: bytes = b"") -> _Exchange:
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
        url = self.endpoint + path
        headers = sign_headers(
            method=method,
            url=url,
            headers={"Content-Type": "application/json"} if payload else {},
            body=payload,
            access_key_id=access_key,
            secret_access_key=secret_key,
            session_token=session_token,
            region=self.region,
            service="lambda",
            signing_time=self.now(),
        )
        try:
            request = self.http_client.build_request(method, url, headers=headers, content=payload)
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


class GetFunctionOperation:
    """Read one Lambda function's name and ARN."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_FUNCTION_DEFINITION

    async def invoke(self, call: Call, input: GetFunctionInput) -> QueryAttempt[FunctionDetails]:
        """Classify signed provider outcomes and bounded metadata."""
        if not isinstance(input, GetFunctionInput) or not _FUNCTION_NAME.fullmatch(input.function_name):
            return _branch("defect", FailureKind.VALIDATION, "Lambda function name is invalid")
        exchange = await self.client._send(call, "GET", "/2015-03-31/functions/" + input.function_name)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Lambda credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Lambda request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Lambda rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(FailureKind.AVAILABILITY, "Lambda is temporarily unavailable", exchange.retry_after)
        if exchange.status == 404:
            return QueryAttempt.branch_result("missing", FunctionDetails(), Receipt())
        if exchange.status != 200:
            return _branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Lambda rejected HTTP {exchange.status}"
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Lambda response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Lambda response was interrupted")
        try:
            document = json.loads(exchange.body)
        except (ValueError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Lambda returned invalid function JSON")
        if not isinstance(document, dict) or not isinstance(document.get("Configuration"), dict):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Lambda returned invalid function JSON")
        configuration = document["Configuration"]
        name = configuration.get("FunctionName")
        arn = configuration.get("FunctionArn")
        if name != input.function_name or not isinstance(arn, str) or not arn:
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Lambda returned invalid function JSON")
        return QueryAttempt.branch_result("found", FunctionDetails(name, arn), Receipt())


def _fields(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected Lambda response object")
    return {key.lower(): field for key, field in value.items()}


def _identity(value: Any) -> FunctionDetails:
    fields = _fields(value)
    name, arn = fields.get("functionname"), fields.get("functionarn")
    if not isinstance(name, str) or not name or not isinstance(arn, str) or not arn:
        raise ValueError("invalid Lambda identity")
    return FunctionDetails(name, arn)


class ListFunctionsOperation:
    """Read one page of function identities in the configured Region."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return LIST_FUNCTIONS_DEFINITION

    async def invoke(self, call: Call, input: ListFunctionsInput) -> QueryAttempt[FunctionPage]:
        """Return public function names, ARNs and the continuation marker."""

        def failure(kind: FailureKind) -> Failure:
            return Failure(kind, "amazon-lambda", "listFunctions", "Lambda function page could not be read")

        if (
            not isinstance(input.marker, str)
            or len(input.marker.encode()) > 2048
            or "\r" in input.marker
            or "\n" in input.marker
            or type(input.max_items) is not int
            or not 0 <= input.max_items <= 50
        ):
            return QueryAttempt.branch_result(
                "defect", FunctionPage(), Receipt(), failure(FailureKind.VALIDATION)
            )
        parameters = {}
        if input.marker:
            parameters["Marker"] = input.marker
        if input.max_items:
            parameters["MaxItems"] = str(input.max_items)
        path = "/2015-03-31/functions"
        if parameters:
            path += "?" + urlencode(parameters, quote_via=quote)
        exchange = await self.client._send(call, "GET", path)
        if exchange.error == "credential":
            return QueryAttempt.branch_result(
                "defect", FunctionPage(), Receipt(), failure(FailureKind.AUTHENTICATION)
            )
        if exchange.error == "request":
            return QueryAttempt.retry(failure(FailureKind.TRANSPORT))
        if exchange.status == 429:
            return QueryAttempt.retry(failure(FailureKind.RATE_LIMIT), exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return QueryAttempt.retry(failure(FailureKind.AVAILABILITY), exchange.retry_after)
        if exchange.status != 200:
            return QueryAttempt.branch_result(
                "providerRejected", FunctionPage(), Receipt(), failure(FailureKind.PROVIDER_REJECTION)
            )
        if exchange.error == "too_large":
            return QueryAttempt.branch_result(
                "invalidResponse", FunctionPage(), Receipt(), failure(FailureKind.RESPONSE_TOO_LARGE)
            )
        if exchange.error:
            return QueryAttempt.retry(failure(FailureKind.TRANSPORT))
        try:
            fields = _fields(json.loads(exchange.body))
            rows = fields.get("functions")
            marker = fields.get("nextmarker")
            if marker is None:
                marker = ""
            if (
                not isinstance(rows, list)
                or len(rows) > 50
                or not isinstance(marker, str)
                or len(marker.encode()) > 2048
            ):
                raise ValueError("invalid Lambda page")
            page = FunctionPage(tuple(_identity(row) for row in rows), marker)
        except (ValueError, TypeError):
            return QueryAttempt.branch_result(
                "invalidResponse", FunctionPage(), Receipt(), failure(FailureKind.PROTOCOL)
            )
        return QueryAttempt.branch_result("listed", page, Receipt())


def _definite_refusal(call: Call, exchange: _Exchange) -> bool:
    if (call.context and call.context.attempt > 1) or exchange.status not in (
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
        return False
    try:
        fields = _fields(json.loads(exchange.body))
    except (ValueError, TypeError):
        return False
    return (
        isinstance(fields.get("message"), str)
        and bool(fields["message"])
        and fields.get("functionarn") in (None, "")
    )


def _write_failure(call: Call, exchange: _Exchange, operation: str) -> tuple[str, Failure, float] | None:
    branch = "retry"
    delay = 0.0
    if exchange.error == "credential":
        kind = FailureKind.AUTHENTICATION
        if not call.context or call.context.attempt <= 1:
            branch = "defect"
    elif exchange.error == "request":
        kind = FailureKind.TRANSPORT
    elif exchange.status == 429 or (exchange.status == 409 and operation == "updateFunctionDescription"):
        kind, delay = FailureKind.RATE_LIMIT, exchange.retry_after
    elif exchange.status == 408 or exchange.status >= 500:
        kind, delay = FailureKind.AVAILABILITY, exchange.retry_after
    else:
        return None
    return (
        branch,
        Failure(kind, "amazon-lambda", operation, "Lambda function write could not be confirmed"),
        delay,
    )


class UpdateFunctionDescriptionOperation:
    """Replace the entire function description."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return UPDATE_FUNCTION_DESCRIPTION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateFunctionDescriptionInput) -> IdempotencyKey:
        """Use the Dex Call ID for this idempotent operation."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: UpdateFunctionDescriptionInput
    ) -> MutationAttempt[FunctionDetails]:
        """Classify one signed Lambda write attempt."""

        def failure(kind: FailureKind) -> Failure:
            return Failure(
                kind,
                "amazon-lambda",
                "updateFunctionDescription",
                "Lambda function write could not be confirmed",
            )

        if (
            not isinstance(input.function_name, str)
            or not _FUNCTION_NAME.fullmatch(input.function_name)
            or not isinstance(input.description, str)
            or len(input.description.encode()) > 256
        ):
            return MutationAttempt.branch_result(
                "defect", FunctionDetails(), Receipt(), failure(FailureKind.VALIDATION)
            )
        body = json.dumps({"Description": input.description}, ensure_ascii=False, separators=(",", ":"))
        for char in ("<", ">", "&", "\u2028", "\u2029"):
            body = body.replace(char, f"\\u{ord(char):04x}")
        exchange = await self.client._send(
            call, "PUT", "/2015-03-31/functions/" + input.function_name + "/configuration", body.encode()
        )
        failed = _write_failure(call, exchange, "updateFunctionDescription")
        if failed:
            branch, why, delay = failed
            if branch == "retry":
                return MutationAttempt.retry(why, delay)
            return MutationAttempt.branch_result(branch, FunctionDetails(), Receipt(), why)
        if exchange.status == 200:
            if exchange.error:
                return MutationAttempt.retry(
                    failure(
                        FailureKind.RESPONSE_TOO_LARGE
                        if exchange.error == "too_large"
                        else FailureKind.TRANSPORT
                    )
                )
            try:
                details = _identity(json.loads(exchange.body))
                if details.name != input.function_name:
                    raise ValueError("unexpected function")
            except (ValueError, TypeError):
                return MutationAttempt.retry(failure(FailureKind.PROTOCOL))
            return MutationAttempt.branch_result("updated", details, Receipt())
        if _definite_refusal(call, exchange):
            if exchange.status == 404:
                return MutationAttempt.branch_result("missing", FunctionDetails(), Receipt())
            return MutationAttempt.branch_result(
                "providerRejected", FunctionDetails(), Receipt(), failure(FailureKind.PROVIDER_REJECTION)
            )
        return MutationAttempt.retry(failure(FailureKind.TRANSPORT))


class DeleteFunctionOperation:
    """Delete the function and all of its versions and aliases."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return DELETE_FUNCTION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteFunctionInput) -> IdempotencyKey:
        """Use the Dex Call ID for this idempotent operation."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteFunctionInput) -> MutationAttempt[FunctionWriteResult]:
        """Classify one signed Lambda write attempt."""

        def failure(kind: FailureKind) -> Failure:
            return Failure(
                kind, "amazon-lambda", "deleteFunction", "Lambda function write could not be confirmed"
            )

        if not isinstance(input.function_name, str) or not _FUNCTION_NAME.fullmatch(input.function_name):
            return MutationAttempt.branch_result(
                "defect", FunctionWriteResult(), Receipt(), failure(FailureKind.VALIDATION)
            )
        exchange = await self.client._send(call, "DELETE", "/2015-03-31/functions/" + input.function_name)
        failed = _write_failure(call, exchange, "deleteFunction")
        if failed:
            branch, why, delay = failed
            if branch == "retry":
                return MutationAttempt.retry(why, delay)
            return MutationAttempt.branch_result(branch, FunctionWriteResult(), Receipt(), why)
        if exchange.status == 204:
            return MutationAttempt.branch_result("deleted", FunctionWriteResult(True), Receipt())
        if _definite_refusal(call, exchange):
            if exchange.status == 404:
                return MutationAttempt.branch_result("deleted", FunctionWriteResult(True), Receipt())
            return MutationAttempt.branch_result(
                "providerRejected", FunctionWriteResult(), Receipt(), failure(FailureKind.PROVIDER_REJECTION)
            )
        return MutationAttempt.retry(failure(FailureKind.TRANSPORT))
