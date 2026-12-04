# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Reddit transport with renewable OAuth credential resolution."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import httpx
from dex_connectors.sdk import Call, CredentialProvider, ReauthorizationRequiredError
from dex_connectors.sdk.providerhttp import (
    MAX_RETRY_AFTER_DELAY_SECONDS,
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

if TYPE_CHECKING:
    from .operations import GetPostOperation
    from .post_listings import ListSubredditPostsOperation, SearchPostsOperation
    from .public_reads import (
        GetSubredditOperation,
        GetSubredditRulesOperation,
        GetUserOperation,
        ListPostCommentsOperation,
        ListSubredditsOperation,
        SearchSubredditsOperation,
    )


@dataclass(frozen=True, slots=True)
class Exchange:
    """One bounded HTTP response or local failure classification."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    location: str = ""


class Client:
    """Resolve Reddit OAuth credentials per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Reddit configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Reddit request limits must be positive")
        if not re.fullmatch(r"[A-Za-z0-9_-]{3,20}", config.reddit_username):
            raise ValueError("Reddit username is invalid")
        self.reddit_username = config.reddit_username
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def get_post(self) -> GetPostOperation:
        """Bind the post Query."""
        from .operations import GetPostOperation

        return GetPostOperation(self)

    def get_user(self) -> GetUserOperation:
        """Read one public Reddit profile."""
        from .public_reads import GetUserOperation

        return GetUserOperation(self)

    def get_subreddit(self) -> GetSubredditOperation:
        """Read the public details of a subreddit."""
        from .public_reads import GetSubredditOperation

        return GetSubredditOperation(self)

    def get_subreddit_rules(self) -> GetSubredditRulesOperation:
        """Read the public rules of a subreddit."""
        from .public_reads import GetSubredditRulesOperation

        return GetSubredditRulesOperation(self)

    def search_subreddits(self) -> SearchSubredditsOperation:
        """Search for public subreddits."""
        from .public_reads import SearchSubredditsOperation

        return SearchSubredditsOperation(self)

    def list_subreddits(self) -> ListSubredditsOperation:
        """Read one page from a subreddit directory."""
        from .public_reads import ListSubredditsOperation

        return ListSubredditsOperation(self)

    def list_post_comments(self) -> ListPostCommentsOperation:
        """Read the top-level comments on one post."""
        from .public_reads import ListPostCommentsOperation

        return ListPostCommentsOperation(self)

    def list_subreddit_posts(self) -> ListSubredditPostsOperation:
        """Read a sorted page of subreddit posts."""
        from .post_listings import ListSubredditPostsOperation

        return ListSubredditPostsOperation(self)

    def search_posts(self) -> SearchPostsOperation:
        """Read a page of matching Reddit posts."""
        from .post_listings import SearchPostsOperation

        return SearchPostsOperation(self)

    async def aclose(self) -> None:
        """Close the transport after Worker shutdown."""
        await self.http_client.aclose()

    async def get(self, call: Call, path: str) -> Exchange:
        """Send one GET without returning provider error text or tokens."""
        try:
            credentials = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return Exchange(error="credential")
        except (ValueError, LookupError, OSError):
            return Exchange(error="refresh")
        token = credentials.access_token.reveal()
        if not is_header_safe_credential(token) or not is_header_safe_credential(credentials.oauth_client_id):
            return Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Bearer " + token,
                    "User-Agent": (
                        f"desktop:{credentials.oauth_client_id}:v0.1.0 (by /u/{self.reddit_username})"
                    ),
                },
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if response.status_code == 429 and retry_after == 0:
                retry_after = _rate_limit_reset_delay(response.headers.get("X-Ratelimit-Reset", ""))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                read_error = ""
            except BodyTooLargeError:
                body, read_error = b"", "too_large"
            except ProviderTransportError:
                body, read_error = b"", "read"
            if token.encode() in body:
                return Exchange(response.status_code, b"", retry_after, "credential")
            return Exchange(
                response.status_code, body, retry_after, read_error, response.headers.get("Location", "")
            )
        finally:
            await response.aclose()


_DECIMAL_DIGITS = r"[0-9](?:_?[0-9])*"
_HEX_DIGITS = r"[0-9a-fA-F](?:_?[0-9a-fA-F])*"
_DECIMAL_SECONDS = re.compile(
    rf"[+-]?(?:{_DECIMAL_DIGITS}(?:\.(?:{_DECIMAL_DIGITS})?)?|\.{_DECIMAL_DIGITS})"
    rf"(?:[eE][+-]?{_DECIMAL_DIGITS})?"
)
_HEX_SECONDS = re.compile(
    rf"[+-]?0[xX](?:_?{_HEX_DIGITS}(?:\.(?:{_HEX_DIGITS})?)?|\.{_HEX_DIGITS})"
    rf"[pP][+-]?{_DECIMAL_DIGITS}"
)


def _rate_limit_reset_delay(value: str) -> float:
    text = value.strip()
    if text.lower() in {"inf", "+inf", "infinity", "+infinity"}:
        return float(MAX_RETRY_AFTER_DELAY_SECONDS)
    try:
        if _DECIMAL_SECONDS.fullmatch(text):
            seconds = float(text)
        elif _HEX_SECONDS.fullmatch(text):
            seconds = float.fromhex(text.replace("_", ""))
        else:
            return 0
    except (ValueError, OverflowError):
        return 0
    if not math.isfinite(seconds) or seconds <= 0:
        return 0
    return float(min(math.ceil(seconds), MAX_RETRY_AFTER_DELAY_SECONDS))
