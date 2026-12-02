# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""SurveyMonkey survey, collector, and response operations."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Generic, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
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
    parse_retry_after,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    CREATE_COLLECTOR_DEFINITION,
    CREATE_SURVEY_DEFINITION,
    DELETE_COLLECTOR_DEFINITION,
    DELETE_RESPONSE_DEFINITION,
    DELETE_SURVEY_DEFINITION,
    GET_COLLECTOR_DEFINITION,
    GET_SURVEY_DEFINITION,
    LIST_COLLECTORS_DEFINITION,
    LIST_RESPONSES_DEFINITION,
    UPDATE_COLLECTOR_DEFINITION,
    UPDATE_SURVEY_DEFINITION,
)
from .client import Client, _failure, _invalid, _is_numeric_id, _Outcome
from .models import (
    CollectorMetadata,
    CollectorsPage,
    CreateCollectorInput,
    CreateSurveyInput,
    DeleteCollectorInput,
    DeleteCollectorOutput,
    DeleteResponseInput,
    DeleteResponseOutput,
    DeleteSurveyInput,
    DeleteSurveyOutput,
    GetCollectorInput,
    GetSurveyInput,
    ListCollectorsInput,
    ListResponsesInput,
    ResponseIDsPage,
    SurveyMetadata,
    UpdateCollectorInput,
    UpdateSurveyInput,
)

Input = TypeVar("Input")
Output = TypeVar("Output")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


class _ResourceQuery(Generic[Input, Output]):
    _definition: QueryDefinition
    _success: str
    _empty: Callable[[], Output]
    _path: Callable[[Input], str]
    _decode: Callable[[Any, Input], Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("SurveyMonkey client is required")
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated query contract."""
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Validate input and read one resource or page."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            path = self._path(input)
        except ValueError:
            return _failure(
                operation, "defect", FailureKind.VALIDATION, "invalid SurveyMonkey input"
            ).with_empty(empty)
        response = await self._client.get(call, operation, path, True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        try:
            return QueryAttempt.branch_result(self._success, self._decode(response, input), Receipt())
        except ValueError:
            return _invalid(operation, empty)


@dataclass(frozen=True, slots=True)
class _Request:
    method: str
    path: str
    payload: dict[str, str] | None = None
    identity: str = ""


@dataclass(frozen=True, slots=True)
class _Response:
    status: int = 0
    retry_after: float = 0
    body: bytes = b""
    error: str = ""


class _ResourceMutation(Generic[Input, Output]):
    _definition: MutationDefinition
    _empty: Callable[[], Output]
    _request: Callable[[Input], _Request]
    _decode: Callable[[Any], Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("SurveyMonkey client is required")
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated mutation contract and send policy."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Use the Dex call identity for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Validate and execute the selected resource mutation."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            request = self._request(input)
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.VALIDATION)
        if request.method == "POST":
            return await self._create(call, operation, request, empty)
        response = await _send(self._client, call, request)
        retry_kind = _retry_kind(response)
        if retry_kind:
            return _retry(operation, retry_kind, response.retry_after)
        if response.error == "credentials":
            return _branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        refused = _is_definite_refusal(response)
        if request.method == "DELETE":
            if (refused and response.status == 404) or _confirmed_delete(response, request.identity):
                return MutationAttempt.branch_result("deleted", self._decode(request.identity), Receipt())
            if refused:
                return _branch(operation, "providerRejected", empty, _refusal_kind(response.status))
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        if refused:
            if response.status == 404:
                return _branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
            return _branch(operation, "providerRejected", empty, _refusal_kind(response.status))
        if response.status != 200:
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        if response.error == "tooLarge":
            return _retry(operation, FailureKind.RESPONSE_TOO_LARGE)
        try:
            return MutationAttempt.branch_result(
                "updated", self._decode(json.loads(response.body)), Receipt()
            )
        except ValueError:
            return _retry(operation, FailureKind.PROTOCOL)

    async def _create(
        self, call: Call, operation: str, request: _Request, empty: Output
    ) -> MutationAttempt[Output]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(operation, FailureKind.AVAILABILITY)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(operation, empty)

        async def send(deadline: datetime) -> _Response:
            return await _send(self._client, call, request, deadline)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return _retry(operation, FailureKind.AVAILABILITY)
        can_resend = response.status in (429, 503)
        if can_resend and not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY)
        at_cap = decision.prior_send_upper_bound + 1 >= call.max_sends
        retry_kind = _retry_kind(response)
        if retry_kind:
            if not can_resend and at_cap:
                return _uncertain(operation, empty)
            return _retry(operation, retry_kind, response.retry_after)
        if decision.prior_send_upper_bound == 0 and _is_definite_refusal(response):
            await _record_can_resend(fence)
            return _branch(operation, "providerRejected", empty, _refusal_kind(response.status))
        if response.error == "credentials" or response.status >= 400:
            if at_cap:
                return _uncertain(operation, empty)
            if operation == "createSurvey":
                return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
            return _retry(operation, FailureKind.PROTOCOL)
        if response.status in (200, 201):
            try:
                return MutationAttempt.branch_result(
                    "created", self._decode(json.loads(response.body)), Receipt()
                )
            except ValueError:
                pass
        return _uncertain(operation, empty) if at_cap else _retry(operation, FailureKind.PROTOCOL)


async def _send(client: Client, call: Call, request: _Request, deadline: datetime | None = None) -> _Response:
    try:
        token = (await client.credentials.resolve(call)).access_token.reveal()
        if not is_header_safe_credential(token):
            return _Response(error="credentials")
    except (LookupError, OSError, ValueError, AttributeError, ReauthorizationRequiredError):
        return _Response(error="credentials")
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
    content = None
    if request.payload is not None:
        headers["Content-Type"] = "application/json"
        content = json.dumps(request.payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    try:
        outbound = client.http_client.build_request(
            request.method, client.base_url + request.path, headers=headers, content=content
        )
        if deadline is not None:
            remaining = max(0, (deadline - datetime.now(UTC)).total_seconds())
            configured = outbound.extensions.get("timeout", {})
            outbound.extensions["timeout"] = {
                phase: min(configured.get(phase) or remaining, remaining)
                for phase in ("connect", "read", "write", "pool")
            }
        response, _ = await send_traced(client.http_client, outbound)
    except (ProviderTransportError, httpx.HTTPError, ValueError):
        return _Response(error="transport")
    try:
        after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
        try:
            body = await read_bounded_body(response, client.max_response_bytes)
        except BodyTooLargeError:
            return _Response(response.status_code, after, error="tooLarge")
        except ProviderTransportError:
            return _Response(response.status_code, after, error="interrupted")
        return _Response(response.status_code, after, body)
    finally:
        await response.aclose()


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _retry_kind(response: _Response) -> FailureKind | None:
    if response.error == "transport":
        return FailureKind.TRANSPORT
    if response.status == 429:
        return FailureKind.RATE_LIMIT
    if response.status == 408 or response.status >= 500 or response.error == "interrupted":
        return FailureKind.AVAILABILITY
    return None


def _refusal_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _is_definite_refusal(response: _Response) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        body = _object(json.loads(response.body))
        return len(body) == 1 and bool(_text(body, "error"))
    except ValueError:
        return False


def _confirmed_delete(response: _Response, identity: str) -> bool:
    if response.error:
        return False
    if response.status == 204:
        return not response.body
    if response.status != 200:
        return False
    try:
        return _text(_object(json.loads(response.body)), "id") == identity
    except ValueError:
        return False


def _mutation_failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "surveymonkey", operation, "SurveyMonkey " + kind.value.lower().replace("_", " "))


def _branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _mutation_failure(operation, kind))


def _retry(operation: str, kind: FailureKind, after: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_mutation_failure(operation, kind), after)


def _uncertain(operation: str, empty: Output) -> MutationAttempt[Output]:
    return MutationAttempt.uncertain(empty, _mutation_failure(operation, FailureKind.AVAILABILITY), Receipt())


def _object(document: Any) -> dict[str, Any]:
    if not isinstance(document, dict):
        raise ValueError("expected a JSON object")
    return document


def _text(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected a text field")
    return value


def _id(value: str) -> str:
    if not _is_numeric_id(value):
        raise ValueError("invalid resource ID")
    return value


def _nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("a nonblank value is required")
    return value


def _survey(value: Any) -> SurveyMetadata:
    document = _object(value)
    return SurveyMetadata(_id(_text(document, "id")), _text(document, "title"))


def _collector(value: Any) -> CollectorMetadata:
    document = _object(value)
    identifier = _id(_text(document, "id"))
    name = _text(document, "name")
    if not name:
        raise ValueError("collector name is missing")
    return CollectorMetadata(
        id=identifier,
        name=name,
        survey_id=_text(document, "survey_id"),
        type=_text(document, "type"),
        url=_text(document, "url"),
    )


def _page_path(survey: str, resource: str, page: int, size: int) -> str:
    if type(page) is not int or type(size) is not int or page < 0 or not 0 <= size <= 100:
        raise ValueError("invalid pagination")
    return f"/surveys/{_id(survey)}/{resource}?page={page or 1}&per_page={size or 50}"


def _page(value: Any, page: int) -> tuple[list[Any], int, int, int]:
    document = _object(value)
    data = document.get("data")
    current, size, total = (document.get(k) for k in ("page", "per_page", "total"))
    if (
        not isinstance(data, list)
        or type(current) is not int
        or type(size) is not int
        or current != (page or 1)
        or size < 1
    ):
        raise ValueError("invalid page")
    if total is None:
        total = 0
    if type(total) is not int or total < 0:
        raise ValueError("invalid total")
    return data, current, size, total


def _collectors_page(value: Any, input: ListCollectorsInput) -> CollectorsPage:
    data, page, size, total = _page(value, input.page)
    collectors = []
    for item in data:
        row = _object(item)
        collectors.append(CollectorMetadata(id=_id(_text(row, "id")), name=_text(row, "name")))
    return CollectorsPage(tuple(collectors), page, size, total)


def _responses_page(value: Any, input: ListResponsesInput) -> ResponseIDsPage:
    data, page, size, total = _page(value, input.page)
    return ResponseIDsPage(tuple(_id(_text(_object(item), "id")) for item in data), page, size, total)


class GetSurveyOperation(_ResourceQuery[GetSurveyInput, SurveyMetadata]):
    """Read one survey's metadata."""

    _definition = GET_SURVEY_DEFINITION
    _empty = staticmethod(SurveyMetadata)
    _success = "found"
    _path = staticmethod(lambda input: "/surveys/" + _id(input.survey_id))
    _decode = staticmethod(lambda value, _input: _survey(value))


class CreateSurveyOperation(_ResourceMutation[CreateSurveyInput, SurveyMetadata]):
    """Create an empty survey with a title."""

    _definition = CREATE_SURVEY_DEFINITION
    _empty = staticmethod(SurveyMetadata)
    _request = staticmethod(lambda input: _Request("POST", "/surveys", {"title": _nonblank(input.title)}))
    _decode = staticmethod(_survey)


class UpdateSurveyOperation(_ResourceMutation[UpdateSurveyInput, SurveyMetadata]):
    """Replace the survey title."""

    _definition = UPDATE_SURVEY_DEFINITION
    _empty = staticmethod(SurveyMetadata)
    _request = staticmethod(
        lambda input: _Request("PATCH", "/surveys/" + _id(input.survey_id), {"title": _nonblank(input.title)})
    )
    _decode = staticmethod(_survey)


class DeleteSurveyOperation(_ResourceMutation[DeleteSurveyInput, DeleteSurveyOutput]):
    """Delete a survey by ID."""

    _definition = DELETE_SURVEY_DEFINITION
    _empty = staticmethod(DeleteSurveyOutput)
    _request = staticmethod(
        lambda input: _Request("DELETE", "/surveys/" + _id(input.survey_id), identity=input.survey_id)
    )
    _decode = staticmethod(DeleteSurveyOutput)


class ListCollectorsOperation(_ResourceQuery[ListCollectorsInput, CollectorsPage]):
    """List one page of a survey's collectors."""

    _definition = LIST_COLLECTORS_DEFINITION
    _empty = staticmethod(CollectorsPage)
    _success = "listed"
    _path = staticmethod(lambda input: _page_path(input.survey_id, "collectors", input.page, input.per_page))
    _decode = staticmethod(_collectors_page)


class GetCollectorOperation(_ResourceQuery[GetCollectorInput, CollectorMetadata]):
    """Read a collector's metadata."""

    _definition = GET_COLLECTOR_DEFINITION
    _empty = staticmethod(CollectorMetadata)
    _success = "found"
    _path = staticmethod(lambda input: "/collectors/" + _id(input.collector_id))
    _decode = staticmethod(lambda value, _input: _collector(value))


class CreateCollectorOperation(_ResourceMutation[CreateCollectorInput, CollectorMetadata]):
    """Create a named weblink collector."""

    _definition = CREATE_COLLECTOR_DEFINITION
    _empty = staticmethod(CollectorMetadata)
    _request = staticmethod(
        lambda input: _Request(
            "POST",
            "/surveys/" + _id(input.survey_id) + "/collectors",
            {"type": "weblink", "name": _nonblank(input.name)},
        )
    )
    _decode = staticmethod(_collector)


class UpdateCollectorOperation(_ResourceMutation[UpdateCollectorInput, CollectorMetadata]):
    """Replace the collector name."""

    _definition = UPDATE_COLLECTOR_DEFINITION
    _empty = staticmethod(CollectorMetadata)
    _request = staticmethod(
        lambda input: _Request(
            "PATCH", "/collectors/" + _id(input.collector_id), {"name": _nonblank(input.name)}
        )
    )
    _decode = staticmethod(_collector)


class DeleteCollectorOperation(_ResourceMutation[DeleteCollectorInput, DeleteCollectorOutput]):
    """Delete a collector by ID."""

    _definition = DELETE_COLLECTOR_DEFINITION
    _empty = staticmethod(DeleteCollectorOutput)
    _request = staticmethod(
        lambda input: _Request(
            "DELETE", "/collectors/" + _id(input.collector_id), identity=input.collector_id
        )
    )
    _decode = staticmethod(DeleteCollectorOutput)


class ListResponsesOperation(_ResourceQuery[ListResponsesInput, ResponseIDsPage]):
    """List one page of response IDs."""

    _definition = LIST_RESPONSES_DEFINITION
    _empty = staticmethod(ResponseIDsPage)
    _success = "listed"
    _path = staticmethod(lambda input: _page_path(input.survey_id, "responses", input.page, input.per_page))
    _decode = staticmethod(_responses_page)


class DeleteResponseOperation(_ResourceMutation[DeleteResponseInput, DeleteResponseOutput]):
    """Delete a response from its collector."""

    _definition = DELETE_RESPONSE_DEFINITION
    _empty = staticmethod(DeleteResponseOutput)
    _request = staticmethod(
        lambda input: _Request(
            "DELETE",
            "/collectors/" + _id(input.collector_id) + "/responses/" + _id(input.response_id),
            identity=input.response_id,
        )
    )
    _decode = staticmethod(DeleteResponseOutput)
