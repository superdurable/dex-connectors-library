# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""WordPress page, post, and user operations with Go-compatible provider decisions."""

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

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
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    CREATE_PAGE_DEFINITION,
    DELETE_PAGE_DEFINITION,
    DELETE_POST_DEFINITION,
    GET_PAGE_DEFINITION,
    GET_USER_DEFINITION,
    LIST_PAGES_DEFINITION,
    LIST_USERS_DEFINITION,
    UPDATE_PAGE_DEFINITION,
    UPDATE_POST_DEFINITION,
    UPDATE_USER_DEFINITION,
)
from .client import Client, Exchange
from .models import (
    CreatedPost,
    CreatePageInput,
    DeletePageInput,
    DeletePostInput,
    GetPageInput,
    GetUserInput,
    ListPagesInput,
    ListUsersInput,
    Page,
    PagePage,
    RenderedText,
    UpdatePageInput,
    UpdatePostInput,
    UpdateUserInput,
    User,
    UserPage,
)


class UpdatePostOperation:
    """Replace the editorial fields of a WordPress post."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return UPDATE_POST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdatePostInput) -> MutationAttempt[CreatedPost]:
        """Replace the editorial fields of a WordPress post."""
        return await _update_post(self._client, call, input)


class DeletePostOperation:
    """Move a WordPress post to Trash."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return DELETE_POST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeletePostInput) -> MutationAttempt[CreatedPost]:
        """Move a WordPress post to Trash."""
        return await _delete_post(self._client, call, input)


class CreatePageOperation:
    """Create a WordPress page."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CREATE_PAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreatePageInput) -> MutationAttempt[Page]:
        """Create a WordPress page."""
        return await _create_page(self._client, call, input)


class GetPageOperation:
    """Read one WordPress page by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return GET_PAGE_DEFINITION

    async def invoke(self, call: Call, input: GetPageInput) -> QueryAttempt[Page]:
        """Read one WordPress page by ID."""
        return await _get_page(self._client, call, input)


class ListPagesOperation:
    """List one WordPress page of pages."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_PAGES_DEFINITION

    async def invoke(self, call: Call, input: ListPagesInput) -> QueryAttempt[PagePage]:
        """List one WordPress page of pages."""
        return await _list_pages(self._client, call, input)


class UpdatePageOperation:
    """Replace the editorial fields of a WordPress page."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return UPDATE_PAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdatePageInput) -> MutationAttempt[Page]:
        """Replace the editorial fields of a WordPress page."""
        return await _update_page(self._client, call, input)


class DeletePageOperation:
    """Move a WordPress page to Trash."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return DELETE_PAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeletePageInput) -> MutationAttempt[Page]:
        """Move a WordPress page to Trash."""
        return await _delete_page(self._client, call, input)


class GetUserOperation:
    """Read a WordPress user summary."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return GET_USER_DEFINITION

    async def invoke(self, call: Call, input: GetUserInput) -> QueryAttempt[User]:
        """Read a WordPress user summary."""
        return await _get_user(self._client, call, input)


class ListUsersOperation:
    """List one page of WordPress user summaries."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_USERS_DEFINITION

    async def invoke(self, call: Call, input: ListUsersInput) -> QueryAttempt[UserPage]:
        """List one page of WordPress user summaries."""
        return await _list_users(self._client, call, input)


class UpdateUserOperation:
    """Replace the display name of a WordPress user."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return UPDATE_USER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateUserInput) -> MutationAttempt[User]:
        """Replace the display name of a WordPress user."""
        return await _update_user(self._client, call, input)


Output = TypeVar("Output")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_POSTS = "/wp-json/wp/v2/posts"
_PAGES = "/wp-json/wp/v2/pages"
_USERS = "/wp-json/wp/v2/users"
_MAX_INT64 = (1 << 63) - 1


async def _get_page(client: Client, call: Call, input: GetPageInput) -> QueryAttempt[Page]:
    return await _read_item(client, call, "getPage", _PAGES, input.page_id, Page(), _decode_page)


async def _get_user(client: Client, call: Call, input: GetUserInput) -> QueryAttempt[User]:
    return await _read_item(client, call, "getUser", _USERS, input.user_id, User(), _decode_user)


async def _list_pages(client: Client, call: Call, input: ListPagesInput) -> QueryAttempt[PagePage]:
    return await _read_page(
        client,
        call,
        "listPages",
        _PAGES,
        input.page,
        input.per_page,
        PagePage(),
        lambda value: PagePage(tuple(_decode_page(item) for item in _list(value))),
    )


async def _list_users(client: Client, call: Call, input: ListUsersInput) -> QueryAttempt[UserPage]:
    return await _read_page(
        client,
        call,
        "listUsers",
        _USERS,
        input.page,
        input.per_page,
        UserPage(),
        lambda value: UserPage(tuple(_decode_user(item) for item in _list(value))),
    )


Resource = TypeVar("Resource", CreatedPost, Page, User)


async def _read_item(
    client: Client,
    call: Call,
    operation: str,
    collection: str,
    id: int,
    empty: Resource,
    decode: Callable[[Any], Resource],
) -> QueryAttempt[Resource]:
    if not _positive_id(id):
        return _query_branch(operation, "defect", empty, FailureKind.VALIDATION)
    return await _read(
        client,
        call,
        operation,
        f"{collection}/{id}",
        "found",
        empty,
        lambda value: _require_identity(decode(value)),
    )


async def _read_page(
    client: Client,
    call: Call,
    operation: str,
    collection: str,
    page: int,
    per_page: int,
    empty: Output,
    decode: Callable[[Any], Output],
) -> QueryAttempt[Output]:
    if (
        type(page) is not int
        or not 0 <= page <= _MAX_INT64
        or type(per_page) is not int
        or not 0 <= per_page <= 100
    ):
        return _query_branch(operation, "defect", empty, FailureKind.VALIDATION)
    query = urlencode({key: value for key, value in (("page", page), ("per_page", per_page)) if value})
    path = collection + ("?" + query if query else "")
    return await _read(client, call, operation, path, "listed", empty, decode)


async def _read(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    branch: str,
    empty: Output,
    decode: Callable[[Any], Output],
) -> QueryAttempt[Output]:
    authorization, is_terminal = await client._authorization_or_reason(call)
    if not authorization:
        if is_terminal:
            return _query_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY))
    request = client.http_client.build_request(
        "GET",
        client.site_url + path,
        headers={"Accept": "application/json", "Authorization": authorization},
    )
    response = await client.request(request)
    status = response.status
    if status == 429:
        return QueryAttempt.retry(_failure(operation, FailureKind.RATE_LIMIT), response.retry_after)
    if response.error == "request" or status in (408, 409) or status >= 500:
        return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), response.retry_after)
    if status == 404:
        return _query_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
    if status != 200:
        return _query_branch(operation, "providerRejected", empty, _rejection_kind(status))
    if response.error == "too_large":
        return _query_branch(operation, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
    if response.error:
        return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY))
    try:
        return QueryAttempt.branch_result(branch, decode(_json(response.body)), Receipt())
    except ValueError:
        return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)


async def _create_page(client: Client, call: Call, input: CreatePageInput) -> MutationAttempt[Page]:
    operation = "createPage"
    if not _valid_editorial_fields(input.title, input.status):
        return _mutation_branch(operation, "defect", Page(), FailureKind.VALIDATION)
    body = _editorial_payload(input.title, input.content, input.status or "draft")
    if len(body) > client.max_post_bytes:
        return _mutation_branch(operation, "defect", Page(), FailureKind.VALIDATION)
    try:
        fence = Fence(
            call, CREATE_PAGE_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
        )
    except ValueError:
        return _mutation_branch(operation, "defect", Page(), FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(operation, FailureKind.AVAILABILITY)
    if decision.marker and decision.marker.provider_id:
        return await _read_back_page(client, call, decision.marker.provider_id)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(Page(), _failure(operation, FailureKind.TRANSPORT), Receipt())
    return await _write(
        client,
        call,
        operation,
        "POST",
        _PAGES,
        "created",
        Page(),
        _decode_page,
        body,
        fence=fence,
        prior_sends=decision.prior_send_upper_bound,
    )


async def _update_post(client: Client, call: Call, input: UpdatePostInput) -> MutationAttempt[CreatedPost]:
    return await _update_editorial(
        client,
        call,
        "updatePost",
        _POSTS,
        input.post_id,
        input.title,
        input.content,
        input.status,
        CreatedPost(),
        _decode_post_receipt,
    )


async def _update_page(client: Client, call: Call, input: UpdatePageInput) -> MutationAttempt[Page]:
    return await _update_editorial(
        client,
        call,
        "updatePage",
        _PAGES,
        input.page_id,
        input.title,
        input.content,
        input.status,
        Page(),
        _decode_page,
    )


async def _update_user(client: Client, call: Call, input: UpdateUserInput) -> MutationAttempt[User]:
    operation = "updateUser"
    if not _positive_id(input.user_id) or not input.name.strip():
        return _mutation_branch(operation, "defect", User(), FailureKind.VALIDATION)
    return await _write(
        client,
        call,
        operation,
        "POST",
        f"{_USERS}/{input.user_id}",
        "updated",
        User(),
        _decode_user,
        _encoded({"name": input.name}),
    )


async def _delete_post(client: Client, call: Call, input: DeletePostInput) -> MutationAttempt[CreatedPost]:
    return await _delete(
        client, call, "deletePost", _POSTS, input.post_id, CreatedPost(), _decode_post_receipt
    )


async def _delete_page(client: Client, call: Call, input: DeletePageInput) -> MutationAttempt[Page]:
    return await _delete(client, call, "deletePage", _PAGES, input.page_id, Page(), _decode_page)


async def _update_editorial(
    client: Client,
    call: Call,
    operation: str,
    collection: str,
    id: int,
    title: str,
    content: str,
    status: str,
    empty: Resource,
    decode: Callable[[Any], Resource],
) -> MutationAttempt[Resource]:
    if not _positive_id(id) or not _valid_editorial_fields(title, status):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    return await _write(
        client,
        call,
        operation,
        "POST",
        f"{collection}/{id}",
        "updated",
        empty,
        decode,
        _editorial_payload(title, content, status),
    )


async def _delete(
    client: Client,
    call: Call,
    operation: str,
    collection: str,
    id: int,
    empty: Resource,
    decode: Callable[[Any], Resource],
) -> MutationAttempt[Resource]:
    if not _positive_id(id):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    return await _write(client, call, operation, "DELETE", f"{collection}/{id}", "deleted", empty, decode)


async def _write(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    branch: str,
    empty: Resource,
    decode: Callable[[Any], Resource],
    payload: bytes | None = None,
    *,
    fence: Fence | None = None,
    prior_sends: int = 0,
) -> MutationAttempt[Resource]:
    if payload is not None and len(payload) > client.max_post_bytes:
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    authorization = await client._authorization(call)
    if not authorization:
        if fence and prior_sends:
            return _retry(operation, FailureKind.AUTHENTICATION)
        if fence:
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return _retry(operation, FailureKind.AVAILABILITY)
        return _mutation_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    headers = {"Accept": "application/json", "Authorization": authorization}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    request = client.http_client.build_request(
        method, client.site_url + path, headers=headers, content=payload
    )

    async def send(deadline: datetime) -> Exchange:
        remaining = max(0, (deadline - datetime.now(UTC)).total_seconds())
        configured = request.extensions.get("timeout", {})
        request.extensions["timeout"] = {
            phase: min(configured.get(phase) or remaining, remaining)
            for phase in ("connect", "read", "write", "pool")
        }
        return await client.request(request)

    if fence:
        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return _retry(operation, FailureKind.AVAILABILITY)
    else:
        response = await client.request(request)
    return await _classify_write(operation, response, branch, empty, decode, fence, prior_sends)


async def _classify_write(
    operation: str,
    response: Exchange,
    branch: str,
    empty: Resource,
    decode: Callable[[Any], Resource],
    fence: Fence | None,
    prior_sends: int,
) -> MutationAttempt[Resource]:
    status = response.status
    if status in (429, 503):
        if fence and not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY)
        kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
        return _retry(operation, kind, response.retry_after)
    if not 200 <= status < 300:
        if prior_sends or not _definite_refusal(response):
            return _retry(operation, FailureKind.AVAILABILITY)
        if fence and not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY)
        if status == 404:
            return _mutation_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
        return _mutation_branch(operation, "providerRejected", empty, _rejection_kind(status))
    if response.error:
        return _retry(operation, FailureKind.RESPONSE_TOO_LARGE)
    try:
        value = _require_identity(decode(_json(response.body)))
    except ValueError:
        return _retry(operation, FailureKind.PROTOCOL)
    if fence:
        try:
            await fence.record_provider_id(str(value.id))
        except CheckpointError:
            return _retry(operation, FailureKind.AVAILABILITY)
    return MutationAttempt.branch_result(branch, value, Receipt())


async def _read_back_page(client: Client, call: Call, provider_id: str) -> MutationAttempt[Page]:
    operation = "createPage"
    if not re.fullmatch(r"\+?[0-9]{1,19}", provider_id) or not _positive_id(int(provider_id)):
        return _retry(operation, FailureKind.PROTOCOL)
    authorization = await client._authorization(call)
    if not authorization:
        return _retry(operation, FailureKind.AVAILABILITY)
    request = client.http_client.build_request(
        "GET",
        f"{client.site_url}{_PAGES}/{provider_id}",
        headers={"Authorization": authorization},
    )
    request.headers.pop("Accept", None)
    response = await client.request(request)
    if response.status == 429 or response.status >= 500 or response.error == "request":
        return _retry(operation, FailureKind.AVAILABILITY)
    if response.status != 200:
        return _retry(operation, FailureKind.PROTOCOL)
    if response.error:
        return _retry(operation, FailureKind.AVAILABILITY)
    try:
        value = _decode_page(_json(response.body))
    except ValueError:
        return _retry(operation, FailureKind.PROTOCOL)
    if value.id != int(provider_id):
        return _retry(operation, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result("created", value, Receipt())


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
        return True
    except (CheckpointError, DispatchNotAllowedError):
        return False


def _definite_refusal(response: Exchange) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        data = _record(_json(response.body))
        if (
            set(data) - {"code", "message", "data"}
            or not _text(data.get("code")).strip()
            or not _text(data.get("message")).strip()
        ):
            return False
        if "data" not in data:
            return True
        details = _record(data["data"])
        return (
            not (set(details) - {"status", "params", "details"})
            and type(details.get("status")) is int
            and details["status"] == response.status
        )
    except ValueError:
        return False


def _decode_page(value: Any) -> Page:
    doc = _record(value)
    title = _record(doc.get("title"))
    return Page(
        _integer(doc.get("id")),
        _text(doc.get("slug")),
        _text(doc.get("status")),
        _text(doc.get("link")),
        RenderedText(_text(title.get("rendered"))),
    )


def _decode_user(value: Any) -> User:
    doc = _record(value)
    return User(_integer(doc.get("id")), _text(doc.get("name")), _text(doc.get("slug")))


def _decode_post_receipt(value: Any) -> CreatedPost:
    doc = _record(value)
    return CreatedPost(_integer(doc.get("id")), _text(doc.get("status")))


def _require_identity(value: Resource) -> Resource:
    if not _positive_id(value.id):
        raise ValueError("WordPress resource identity is missing")
    return value


def _positive_id(value: int) -> bool:
    return type(value) is int and 0 < value <= _MAX_INT64


def _integer(value: Any) -> int:
    if value is None:
        return 0
    if type(value) is int and -_MAX_INT64 - 1 <= value <= _MAX_INT64:
        return value
    raise ValueError("WordPress returned an invalid integer")


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    raise ValueError("WordPress returned a non-text field")


def _record(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    raise ValueError("WordPress response is not an object")


def _list(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("WordPress page is not an array")
    return value


def _valid_editorial_fields(title: str, status: str) -> bool:
    return bool(title.strip()) and status in ("", "draft", "publish")


def _editorial_payload(title: str, content: str, status: str) -> bytes:
    return _encoded({"title": title, "content": content, "status": status})


def _encoded(value: dict[str, str]) -> bytes:
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    for char in "<>&\u2028\u2029":
        payload = payload.replace(char, f"\\u{ord(char):04x}")
    return payload.encode()


def _reject_constant(value: str) -> Any:
    raise ValueError("WordPress response contains a non-JSON number")


def _json(body: bytes) -> Any:
    return json.loads(body, parse_constant=_reject_constant)


def _rejection_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(
        kind, "wordpress", operation, f"WordPress {operation}: {kind.value.lower().replace('_', ' ')}"
    )


def _query_branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _mutation_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), delay)
