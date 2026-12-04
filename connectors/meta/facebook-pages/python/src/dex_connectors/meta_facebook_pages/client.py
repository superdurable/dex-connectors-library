# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Meta Graph API metadata reads with Go-compatible provider decisions."""

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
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
    DELETE_POST_DEFINITION,
    GET_POST_DEFINITION,
    LIST_POSTS_DEFINITION,
    UPDATE_POST_DEFINITION,
)
from ._graph_error import decode_graph_error
from .models import (
    ChangedPost,
    DeletePostInput,
    GetPostInput,
    ListPostsInput,
    PagePostMetadata,
    PagePostsPage,
    UpdatePostInput,
)
from .publish import PublishTextPostOperation, _is_terminal_credential_error

Output = TypeVar("Output")
_NUMERIC_ID = re.compile(r"[0-9]{1,40}\Z")
_POST_ID = re.compile(r"[0-9]{1,40}(?:_[0-9]{1,40})?\Z")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A classified provider branch or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply this decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _decision(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "facebook-pages", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _decision(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid JSON"
    ).with_empty(empty)


def _numeric_id(value: object) -> bool:
    return isinstance(value, str) and _NUMERIC_ID.fullmatch(value) is not None


class Client:
    """Resolve a Page token per call and read bounded Graph API responses."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Facebook Pages configuration and credentials are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Meta response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Meta timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_posts(self) -> "ListPostsOperation":
        """Bind the Page feed Query."""
        return ListPostsOperation(self)

    def get_post(self) -> "GetPostOperation":
        """Bind the post metadata Query."""
        return GetPostOperation(self)

    def publish_text_post(self) -> PublishTextPostOperation:
        """Bind the Page publishing Mutation."""
        return PublishTextPostOperation(self)

    def update_post(self) -> "UpdatePostOperation":
        """Bind the absolute message replacement Mutation."""
        return UpdatePostOperation(self)

    def delete_post(self) -> "DeletePostOperation":
        """Bind the post deletion Mutation."""
        return DeletePostOperation(self)

    async def aclose(self) -> None:
        """Close the owned transport."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str) -> Any:
        """Fetch JSON or classify a provider failure without exposing its body."""
        access_token = await self._resolve_page_token(call, operation, can_retry_credentials=True)
        if isinstance(access_token, _Outcome):
            return access_token
        try:
            response = await self._send_graph_request("GET", path, access_token)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Outcome(
                "",
                Failure(FailureKind.TRANSPORT, "facebook-pages", operation, "Meta request failed"),
                True,
            )
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.RATE_LIMIT,
                        "facebook-pages",
                        operation,
                        "Meta rate limited the request",
                    ),
                    True,
                    retry_after,
                )
            if status == 408 or status >= 500:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.AVAILABILITY,
                        "facebook-pages",
                        operation,
                        "Meta is temporarily unavailable",
                    ),
                    True,
                    retry_after,
                )
            if status >= 400:
                try:
                    error_body = await read_bounded_body(response, self.max_response_bytes)
                except (BodyTooLargeError, ProviderTransportError):
                    error_body = b""
                if access_token.encode() in error_body:
                    return _decision(
                        operation,
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "connection credentials are unavailable or invalid",
                    )
                graph_error = decode_graph_error(error_body)
                if graph_error is not None and (graph_error.is_throttled or graph_error.is_transient):
                    kind = FailureKind.RATE_LIMIT if graph_error.is_throttled else FailureKind.AVAILABILITY
                    message = (
                        "Meta rate limited the request"
                        if graph_error.is_throttled
                        else "Meta reported a transient error"
                    )
                    return _Outcome(
                        "", Failure(kind, "facebook-pages", operation, message), True, retry_after
                    )
            if status == 404:
                return _decision(
                    operation, "notFound", FailureKind.NOT_FOUND, "Meta did not find the resource"
                )
            if status != 200:
                return _decision(
                    operation,
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    f"Meta rejected HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _decision(
                    operation,
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Meta response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.TRANSPORT, "facebook-pages", operation, "Meta response was interrupted"
                    ),
                    True,
                )
            if access_token.encode() in body:
                return _decision(
                    operation,
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "connection credentials are unavailable or invalid",
                )
            try:
                return json.loads(body)
            except (ValueError, UnicodeDecodeError):
                return _decision(
                    operation, "invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid JSON"
                )
        finally:
            await response.aclose()

    async def _change_post(
        self, call: Call, operation: str, post_id: str, *, message: str | None = None
    ) -> MutationAttempt[ChangedPost]:
        access_token = await self._resolve_page_token(call, operation, can_retry_credentials=False)
        if isinstance(access_token, _Outcome):
            return MutationAttempt.branch_result(
                access_token.branch, ChangedPost(""), Receipt(), access_token.failure
            )
        is_delete = message is None
        form = None if is_delete else urlencode({"message": message}).encode()
        try:
            response = await self._send_graph_request(
                "DELETE" if is_delete else "POST", "/" + post_id, access_token, form
            )
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _retry_post_change(operation, FailureKind.TRANSPORT, "Meta request failed")

        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            body_issue = None
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                body = b""
                body_issue = FailureKind.RESPONSE_TOO_LARGE
            except ProviderTransportError:
                body = b""
                body_issue = FailureKind.TRANSPORT
        finally:
            await response.aclose()
        if access_token.encode() in body:
            return _post_change_failure(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if status == 429:
            return _retry_post_change(
                operation, FailureKind.RATE_LIMIT, "Meta rate limited the post change", retry_after
            )
        if status == 408 or status >= 500:
            return _retry_post_change(
                operation, FailureKind.AVAILABILITY, "Meta post change outcome is not confirmed", retry_after
            )
        if not 200 <= status < 300:
            return _classify_post_refusal(operation, status, body, retry_after)
        if body_issue is not None:
            explanation = (
                "Meta write response exceeded the configured limit"
                if body_issue == FailureKind.RESPONSE_TOO_LARGE
                else "Meta response was interrupted"
            )
            return _retry_post_change(operation, body_issue, explanation)
        if is_delete and status == 204 and not body:
            return MutationAttempt.branch_result("deleted", ChangedPost(post_id), Receipt())
        try:
            decoded = json.loads(body)
        except ValueError:
            decoded = None
        if not isinstance(decoded, dict) or decoded.get("success") is not True:
            return _retry_post_change(
                operation, FailureKind.PROTOCOL, "Meta write response did not confirm the result"
            )
        return MutationAttempt.branch_result(
            "deleted" if is_delete else "updated", ChangedPost(post_id), Receipt()
        )

    async def _resolve_page_token(
        self, call: Call, operation: str, *, can_retry_credentials: bool
    ) -> str | _Outcome:
        try:
            credential = await self.credentials.resolve(call)
        except Exception as error:
            if can_retry_credentials and not _is_terminal_credential_error(error):
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.AVAILABILITY,
                        "facebook-pages",
                        operation,
                        "connection credentials are temporarily unavailable",
                    ),
                    True,
                )
            return _decision(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        try:
            access_token = credential.page_access_token.reveal()
            if not is_header_safe_credential(access_token):
                raise ValueError("invalid Page token")
        except (ValueError, AttributeError):
            return _decision(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        return access_token

    async def _send_graph_request(
        self, method: str, path: str, access_token: str, form: bytes | None = None
    ) -> httpx.Response:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer " + access_token,
            "User-Agent": "Dex Connector (https://superdurable.io)",
        }
        if form is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        request = self.http_client.build_request(method, self.base_url + path, headers=headers, content=form)
        response, _ = await send_traced(self.http_client, request)
        return response


class ListPostsOperation:
    """Read one Page feed page without comments or reactions."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Page feed contract."""
        return LIST_POSTS_DEFINITION

    async def invoke(self, call: Call, input: ListPostsInput) -> QueryAttempt[PagePostsPage]:
        """Read one bounded feed page or select an optional branch."""
        empty = PagePostsPage()
        if (
            not isinstance(input, ListPostsInput)
            or not _numeric_id(input.page_id)
            or not isinstance(input.after, str)
            or len(input.after) > 4096
            or any(char in input.after for char in "\r\n\x00")
        ):
            return _decision(
                "listPosts", "defect", FailureKind.VALIDATION, "Page ID or cursor is invalid"
            ).with_empty(empty)
        query = {"fields": "id,message,created_time,permalink_url", "limit": "100"}
        if input.after:
            query["after"] = input.after
        response = await self.client.get(call, "listPosts", f"/{input.page_id}/feed?{urlencode(query)}")
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        if (
            not isinstance(response, dict)
            or not isinstance(response.get("data"), list)
            or len(response["data"]) > 100
        ):
            return _invalid("listPosts", empty)
        paging = response.get("paging") or {}
        if not isinstance(paging, dict):
            return _invalid("listPosts", empty)
        cursors = paging.get("cursors") or {}
        if not isinstance(cursors, dict):
            return _invalid("listPosts", empty)
        after = cursors.get("after") or ""
        if not isinstance(after, str) or len(after) > 4096:
            return _invalid("listPosts", empty)
        posts = []
        for item in response["data"]:
            post = _project_post(item)
            if post is None:
                return _invalid("listPosts", empty)
            posts.append(post)
        return QueryAttempt.branch_result("listed", PagePostsPage(tuple(posts), after), Receipt())


class GetPostOperation:
    """Read one Page post's public metadata."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated post lookup contract."""
        return GET_POST_DEFINITION

    async def invoke(self, call: Call, input: GetPostInput) -> QueryAttempt[PagePostMetadata]:
        """Read one post without comments, reactions, or audience data."""
        empty = PagePostMetadata()
        if not isinstance(input, GetPostInput) or not _post_id(input.post_id):
            return _decision("getPost", "defect", FailureKind.VALIDATION, "post ID is invalid").with_empty(
                empty
            )
        query = urlencode({"fields": "id,message,created_time,permalink_url"})
        response = await self.client.get(call, "getPost", f"/{input.post_id}?{query}")
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        post = _project_post(response)
        if post is None:
            return _invalid("getPost", empty)
        return QueryAttempt.branch_result("found", post, Receipt())


def _post_id(value: object) -> bool:
    return isinstance(value, str) and _POST_ID.fullmatch(value) is not None


def _project_post(value: object) -> PagePostMetadata | None:
    if not isinstance(value, dict) or not _post_id(value.get("id")):
        return None
    message = value.get("message") or ""
    created_time = value.get("created_time")
    permalink_url = value.get("permalink_url") or ""
    if (
        not isinstance(message, str)
        or not isinstance(created_time, str)
        or not created_time
        or not isinstance(permalink_url, str)
        or (permalink_url and not permalink_url.startswith("https://"))
    ):
        return None
    return PagePostMetadata(value["id"], message, created_time, permalink_url)


class UpdatePostOperation:
    """Replace the complete message of a Facebook Page post."""

    def __init__(self, client: Client) -> None:
        """Bind the Page client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated replacement contract."""
        return UPDATE_POST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdatePostInput) -> IdempotencyKey:
        """Correlate repeat-safe updates through one Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdatePostInput) -> MutationAttempt[ChangedPost]:
        """Validate the ID and UTF-8 message before replacing the text."""
        message = input.message
        try:
            is_valid_message = bool(message.strip()) and len(message.encode()) <= 65536
        except UnicodeEncodeError:
            is_valid_message = False
        if not _post_id(input.post_id) or not is_valid_message:
            return _post_change_failure(
                "updatePost", "defect", FailureKind.VALIDATION, "post ID or message is invalid"
            )
        return await self.client._change_post(call, "updatePost", input.post_id, message=message)


class DeletePostOperation:
    """Delete one Facebook Page post by its Graph API identity."""

    def __init__(self, client: Client) -> None:
        """Bind the Page client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deletion contract."""
        return DELETE_POST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeletePostInput) -> IdempotencyKey:
        """Correlate repeat-safe deletion attempts through one Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeletePostInput) -> MutationAttempt[ChangedPost]:
        """Validate the ID and delete the post."""
        if not _post_id(input.post_id):
            return _post_change_failure("deletePost", "defect", FailureKind.VALIDATION, "post ID is invalid")
        return await self.client._change_post(call, "deletePost", input.post_id)


def _classify_post_refusal(
    operation: str, status: int, body: bytes, retry_after: float
) -> MutationAttempt[ChangedPost]:
    graph_error = decode_graph_error(body) if status >= 400 else None
    if graph_error is not None:
        if graph_error.is_throttled:
            return _retry_post_change(
                operation, FailureKind.RATE_LIMIT, "Meta rate limited the post change", retry_after
            )
        if graph_error.is_transient:
            return _retry_post_change(
                operation, FailureKind.AVAILABILITY, "Meta reported a transient error", retry_after
            )
        if graph_error.code and status in {400, 401, 403, 404, 411, 413, 414, 415, 422}:
            if status == 404:
                return _post_change_failure(
                    operation, "notFound", FailureKind.NOT_FOUND, "Meta did not find the post"
                )
            return _post_change_failure(
                operation, "providerRejected", FailureKind.PROVIDER_REJECTION, f"Meta rejected HTTP {status}"
            )
    return _retry_post_change(
        operation, FailureKind.TRANSPORT, "Meta post change outcome is unknown", retry_after
    )


def _retry_post_change(
    operation: str, kind: FailureKind, message: str, retry_after: float = 0
) -> MutationAttempt[ChangedPost]:
    return MutationAttempt.retry(Failure(kind, "facebook-pages", operation, message), retry_after)


def _post_change_failure(
    operation: str, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[ChangedPost]:
    return MutationAttempt.branch_result(
        branch, ChangedPost(""), Receipt(), Failure(kind, "facebook-pages", operation, message)
    )
