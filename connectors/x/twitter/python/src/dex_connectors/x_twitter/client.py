# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded X post reads with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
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
from ._generated.definitions import GET_POST_DEFINITION, GET_USER_DEFINITION, SEARCH_RECENT_POSTS_DEFINITION
from .models import GetPostInput, GetUserInput, PostMetadata, PostPage, SearchRecentPostsInput, UserMetadata


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


Output = TypeVar("Output", PostMetadata, UserMetadata, PostPage)


def _branch(
    operation: str, empty: Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, empty, Receipt(), Failure(kind, "x-twitter", operation, message)
    )


def _http_outcome(exchange: _Exchange, operation: str, empty: Output) -> QueryAttempt[Output] | None:
    if exchange.error == "credential":
        return _branch(
            operation, empty, "defect", FailureKind.AUTHENTICATION, "X credentials are unavailable or invalid"
        )
    if exchange.error == "request":
        return QueryAttempt.retry(Failure(FailureKind.TRANSPORT, "x-twitter", operation, "X request failed"))
    if exchange.status == 429:
        return QueryAttempt.retry(
            Failure(FailureKind.RATE_LIMIT, "x-twitter", operation, "X rate limited the request"),
            exchange.retry_after,
        )
    if exchange.status == 408 or exchange.status >= 500:
        return QueryAttempt.retry(
            Failure(FailureKind.AVAILABILITY, "x-twitter", operation, "X is temporarily unavailable"),
            exchange.retry_after,
        )
    if exchange.status == 404 and operation != "searchRecentPosts":
        return _branch(
            operation, empty, "notFound", FailureKind.NOT_FOUND, "X did not expose the requested resource"
        )
    if exchange.status != 200:
        return _branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"X rejected HTTP {exchange.status}",
        )
    if exchange.error == "too_large":
        return _branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "X response exceeded the configured limit",
        )
    if exchange.error:
        return QueryAttempt.retry(
            Failure(FailureKind.TRANSPORT, "x-twitter", operation, "X response was interrupted")
        )
    return None


def _valid_post_id(post_id: object) -> bool:
    return (
        isinstance(post_id, str)
        and 1 <= len(post_id) <= 20
        and post_id[0] != "0"
        and post_id.isascii()
        and post_id.isdecimal()
    )


_PROBLEM_TYPE_PREFIXES = ("https://api.x.com/2/problems/", "https://api.twitter.com/2/problems/")


def _problem_type(problem_type: str) -> str:
    """Return the final segment of an api.x.com or legacy api.twitter.com problem type."""
    for prefix in _PROBLEM_TYPE_PREFIXES:
        if problem_type.startswith(prefix):
            return problem_type[len(prefix) :]
    return ""


def _fields(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("X object expected")
    return {name.lower(): field for name, field in value.items()}


def _text(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("X string expected")
    return value


def _has_text(value: str) -> bool:
    return any(not ch.isspace() or ch in "\x1c\x1d\x1e\x1f" for ch in value)


def _envelope(body: bytes) -> dict[str, Any]:
    return _fields(json.loads(body.decode("utf-8", errors="replace"), parse_constant=_invalid_number))


def _invalid_number(value: str) -> None:
    raise ValueError("X returned an invalid JSON number")


def _lookup_data(body: bytes, *, user: bool) -> dict[str, Any] | str:
    raw = _envelope(body)
    errors = raw.get("errors")
    if errors is not None and not isinstance(errors, list):
        raise ValueError("X errors are not an array")
    problems = [_problem_type(_text(_fields(entry).get("type"))) for entry in errors or []]
    if raw.get("data") is not None:
        return _fields(raw["data"])
    denied = False
    for problem in problems:
        if problem == "resource-not-found":
            return "notFound"
        if problem in ("not-authorized-for-resource", "client-forbidden"):
            if user:
                return "providerRejected"
            denied = True
    if denied:
        return "providerRejected"
    raise ValueError("X lookup data missing")


def _decode_post(body: bytes, requested_post_id: str) -> PostMetadata | str:
    data = _lookup_data(body, user=False)
    if isinstance(data, str):
        return data
    text = _text(data.get("text"))
    if data.get("id") != requested_post_id or not _has_text(text):
        raise ValueError("Post identity or text missing")
    return PostMetadata(requested_post_id, text)


def _decode_user(body: bytes, username: str) -> UserMetadata | str:
    data = _lookup_data(body, user=True)
    if isinstance(data, str):
        return data
    profile = UserMetadata(_text(data.get("id")), _text(data.get("name")), _text(data.get("username")))
    if (
        not _valid_post_id(profile.id)
        or not _has_text(profile.name)
        or len(profile.username) != len(username)
        or profile.username.casefold() != username.lower()
    ):
        raise ValueError("X returned an incomplete user")
    return profile


def _decode_page(body: bytes) -> PostPage:
    document = _envelope(body)
    if document.get("meta") is None:
        raise ValueError("X omitted search metadata")
    meta = _fields(document["meta"])
    count = meta.get("result_count")
    count = 0 if count is None else count
    data = document.get("data")
    if data is None:
        data = []
    if not isinstance(data, list) or type(count) is not int or count != len(data):
        raise ValueError("X returned an invalid search result count")
    posts = []
    for item in data:
        row = _fields(item)
        post = PostMetadata(_text(row.get("id")), _text(row.get("text")))
        if not _valid_post_id(post.id) or not _has_text(post.text):
            raise ValueError("X returned an incomplete Post")
        posts.append(post)
    return PostPage(tuple(posts), _text(meta.get("next_token")))


class Client:
    """Resolve a Bearer token per call and read selected post metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("X configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("X request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_post(self) -> GetPostOperation:
        """Bind the getPost Query to this client."""
        return GetPostOperation(self)

    def get_user(self) -> GetUserOperation:
        """Bind the public user lookup to this client."""
        return GetUserOperation(self)

    def search_recent_posts(self) -> SearchRecentPostsOperation:
        """Bind the recent public Post search to this client."""
        return SearchRecentPostsOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, path: str) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.access_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(token):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={"Accept": "application/json", "Authorization": "Bearer " + token},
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
            if token.encode() in body:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="credential")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetPostOperation:
    """Read one Post's ID and text."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_POST_DEFINITION

    async def invoke(self, call: Call, input: GetPostInput) -> QueryAttempt[PostMetadata]:
        """Classify post lookup outcomes consistently with Go."""
        if not isinstance(input, GetPostInput) or not _valid_post_id(input.post_id):
            return _branch(
                "getPost",
                PostMetadata(),
                "defect",
                FailureKind.VALIDATION,
                "Post ID must be 1–20 decimal digits",
            )
        exchange = await self.client._get(call, "/tweets/" + input.post_id)
        outcome = _http_outcome(exchange, "getPost", PostMetadata())
        if outcome is not None:
            return outcome
        try:
            post = _decode_post(exchange.body, input.post_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch(
                "getPost",
                PostMetadata(),
                "invalidResponse",
                FailureKind.PROTOCOL,
                "X returned invalid Post JSON",
            )
        if isinstance(post, str):
            if post == "notFound":
                return _branch(
                    "getPost", PostMetadata(), "notFound", FailureKind.NOT_FOUND, "X did not expose the Post"
                )
            return _branch(
                "getPost",
                PostMetadata(),
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "X denied access to the Post",
            )
        return QueryAttempt.branch_result("found", post, Receipt())


class GetUserOperation:
    """Read one public X profile by username."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated user lookup contract."""
        return GET_USER_DEFINITION

    async def invoke(self, call: Call, input: GetUserInput) -> QueryAttempt[UserMetadata]:
        """Fetch the profile, classifying missing or restricted users separately."""
        if (
            not isinstance(input, GetUserInput)
            or not isinstance(input.username, str)
            or not re.fullmatch(r"[a-zA-Z0-9_]{1,15}", input.username)
        ):
            return _branch(
                "getUser", UserMetadata(), "defect", FailureKind.VALIDATION, "X username is invalid"
            )
        exchange = await self.client._get(call, "/users/by/username/" + input.username)
        outcome = _http_outcome(exchange, "getUser", UserMetadata())
        if outcome is not None:
            return outcome
        try:
            user = _decode_user(exchange.body, input.username)
        except ValueError:
            return _branch(
                "getUser",
                UserMetadata(),
                "invalidResponse",
                FailureKind.PROTOCOL,
                "X returned invalid user JSON",
            )
        if isinstance(user, str):
            kind = FailureKind.NOT_FOUND if user == "notFound" else FailureKind.PROVIDER_REJECTION
            return _branch("getUser", UserMetadata(), user, kind, "X did not expose the user")
        return QueryAttempt.branch_result("found", user, Receipt())


class SearchRecentPostsOperation:
    """Search one page of public Posts from the last seven days."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated recent search contract."""
        return SEARCH_RECENT_POSTS_DEFINITION

    async def invoke(self, call: Call, input: SearchRecentPostsInput) -> QueryAttempt[PostPage]:
        """Return matching Posts in provider order and the optional cursor."""
        if (
            not isinstance(input, SearchRecentPostsInput)
            or not isinstance(input.query, str)
            or not _has_text(input.query)
            or len(input.query.encode()) > 4096
            or type(input.max_results) is not int
            or input.max_results != 0
            and not 10 <= input.max_results <= 100
            or not isinstance(input.next_token, str)
            or len(input.next_token.encode()) > 2048
        ):
            return _branch(
                "searchRecentPosts",
                PostPage(),
                "defect",
                FailureKind.VALIDATION,
                "X search query or pagination is invalid",
            )
        parameters = {"query": input.query}
        if input.max_results:
            parameters["max_results"] = str(input.max_results)
        if input.next_token:
            parameters["next_token"] = input.next_token
        exchange = await self.client._get(
            call, "/tweets/search/recent?" + urlencode(sorted(parameters.items()))
        )
        outcome = _http_outcome(exchange, "searchRecentPosts", PostPage())
        if outcome is not None:
            return outcome
        try:
            page = _decode_page(exchange.body)
        except ValueError:
            return _branch(
                "searchRecentPosts",
                PostPage(),
                "invalidResponse",
                FailureKind.PROTOCOL,
                "X returned invalid search JSON",
            )
        return QueryAttempt.branch_result("found", page, Receipt())
