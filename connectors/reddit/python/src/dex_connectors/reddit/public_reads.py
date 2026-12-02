# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Profile, subreddit, and comment reads through the Reddit Data API."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Any, Never, TypeVar
from urllib.parse import quote, unquote, urlencode, urlsplit

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt
from dex_connectors.sdk.providerhttp import read_error_tokens

from ._generated import definitions
from .client import Client, Exchange
from .models import (
    Comment,
    CommentPage,
    GetSubredditInput,
    GetSubredditRulesInput,
    GetUserInput,
    ListPostCommentsInput,
    ListSubredditsInput,
    SearchSubredditsInput,
    Subreddit,
    SubredditPage,
    SubredditRule,
    SubredditRules,
    UserProfile,
)

_REDDIT_WEB_ORIGIN = "https://www.reddit.com"
_POST_ID = re.compile(r"t3_[a-z0-9]{1,20}")
_SUBREDDIT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_]{1,20}")
_USERNAME = re.compile(r"[A-Za-z0-9_-]{3,20}")
_ACCESS_REASONS = frozenset({"private", "quarantined", "gated", "gold_only", "banned"})
_GO_SPACES = (
    "\t\n\v\f\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)
_Output = TypeVar("_Output")


class GetUserOperation:
    """Read the public profile of one Reddit username."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated public profile Query."""
        return definitions.GET_USER_DEFINITION

    async def invoke(self, call: Call, input: GetUserInput) -> QueryAttempt[UserProfile]:
        """Resolve a username without a u/ prefix."""
        operation = "getUser"
        if not _USERNAME.fullmatch(input.username):
            return _defect(operation, UserProfile(), "Reddit username is invalid")
        return await _read(
            self.client,
            call,
            operation,
            UserProfile(),
            f"/user/{input.username}/about?raw_json=1",
            "found",
            lambda body: _user_profile(body, input.username),
            missing="notFound",
        )


class GetSubredditOperation:
    """Read the public metadata of one subreddit."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated community Query."""
        return definitions.GET_SUBREDDIT_DEFINITION

    async def invoke(self, call: Call, input: GetSubredditInput) -> QueryAttempt[Subreddit]:
        """Resolve a subreddit name without an r/ prefix."""
        operation = "getSubreddit"
        if not _SUBREDDIT_NAME.fullmatch(input.subreddit):
            return _defect(operation, Subreddit(), "Reddit subreddit name is invalid")
        return await _read(
            self.client,
            call,
            operation,
            Subreddit(),
            f"/r/{input.subreddit}/about?raw_json=1",
            "found",
            lambda body: _subreddit_about(body, input.subreddit),
            subreddit_missing="unavailable",
        )


class GetSubredditRulesOperation:
    """Read one subreddit's public moderation rules."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated rules Query."""
        return definitions.GET_SUBREDDIT_RULES_DEFINITION

    async def invoke(self, call: Call, input: GetSubredditRulesInput) -> QueryAttempt[SubredditRules]:
        """Return rules in provider order."""
        operation = "getSubredditRules"
        if not _SUBREDDIT_NAME.fullmatch(input.subreddit):
            return _defect(operation, SubredditRules(), "Reddit subreddit name is invalid")
        return await _read(
            self.client,
            call,
            operation,
            SubredditRules(),
            f"/r/{input.subreddit}/about/rules?raw_json=1",
            "found",
            _subreddit_rules,
            subreddit_missing="unavailable",
        )


class SearchSubredditsOperation:
    """Search for public subreddits by name or description."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated subreddit search Query."""
        return definitions.SEARCH_SUBREDDITS_DEFINITION

    async def invoke(self, call: Call, input: SearchSubredditsInput) -> QueryAttempt[SubredditPage]:
        """Return one bounded result page and its continuation cursor."""
        operation = "searchSubreddits"
        query = _page_query(input.limit, input.after, "t5_")
        if query is None or not _bounded_search(input.query, byte_limit=True):
            return _defect(operation, SubredditPage(), "Reddit subreddit search input is invalid")
        query["q"] = input.query
        return await _read(
            self.client,
            call,
            operation,
            SubredditPage(),
            _path("/subreddits/search", query),
            "searched",
            lambda body: _subreddit_page(body, input.limit or 25),
        )


class ListSubredditsOperation:
    """Read one page of a public Reddit subreddit directory."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated directory Query."""
        return definitions.LIST_SUBREDDITS_DEFINITION

    async def invoke(self, call: Call, input: ListSubredditsInput) -> QueryAttempt[SubredditPage]:
        """List popular, new, or default subreddits."""
        operation = "listSubreddits"
        directory = input.directory or "popular"
        query = _page_query(input.limit, input.after, "t5_")
        if query is None or directory not in ("popular", "new", "default"):
            return _defect(operation, SubredditPage(), "Reddit subreddit directory input is invalid")
        return await _read(
            self.client,
            call,
            operation,
            SubredditPage(),
            _path(f"/subreddits/{directory}", query),
            "listed",
            lambda body: _subreddit_page(body, input.limit or 25),
        )


class ListPostCommentsOperation:
    """Read only top-level comments for one Reddit post."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated top-level comments Query."""
        return definitions.LIST_POST_COMMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListPostCommentsInput) -> QueryAttempt[CommentPage]:
        """Read a bounded page and discard deferred comment placeholders."""
        operation = "listPostComments"
        query = _page_query(input.limit, "", "t3_")
        if query is None or not _POST_ID.fullmatch(input.post_id):
            return _defect(operation, CommentPage(), "Reddit post ID or comment limit is invalid")
        query["depth"] = "1"
        return await _read(
            self.client,
            call,
            operation,
            CommentPage(),
            _path(f"/comments/{input.post_id[3:]}", query),
            "listed",
            lambda body: _comment_page(body, input.post_id, input.limit or 25),
            missing="postUnavailable",
        )


def _branch(
    operation: str, empty: _Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), Failure(kind, "reddit", operation, message))


def _defect(operation: str, empty: _Output, message: str) -> QueryAttempt[_Output]:
    return _branch(operation, empty, "defect", FailureKind.VALIDATION, message)


async def _read(
    client: Client,
    call: Call,
    operation: str,
    empty: _Output,
    path: str,
    success: str,
    decode: Callable[[Any], _Output],
    *,
    missing: str = "",
    subreddit_missing: str = "",
) -> QueryAttempt[_Output]:
    exchange = await client.get(call, path)
    if exchange.error == "credential":
        return _branch(
            operation, empty, "defect", FailureKind.AUTHENTICATION, "Reddit credentials are unavailable"
        )
    if exchange.error in ("request", "refresh"):
        return QueryAttempt.retry(
            Failure(FailureKind.TRANSPORT, "reddit", operation, "Reddit request failed")
        )
    delay = exchange.retry_after
    if exchange.status == 429:
        return QueryAttempt.retry(
            Failure(FailureKind.RATE_LIMIT, "reddit", operation, "Reddit rate limited the request"), delay
        )
    if exchange.status == 408 or exchange.status >= 500:
        return QueryAttempt.retry(
            Failure(FailureKind.AVAILABILITY, "reddit", operation, "Reddit is temporarily unavailable"), delay
        )
    if exchange.error == "too_large":
        return _branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Reddit response exceeded the configured limit",
        )
    if exchange.error:
        return QueryAttempt.retry(
            Failure(FailureKind.TRANSPORT, "reddit", operation, "Reddit response was interrupted")
        )
    if subreddit_missing:
        kind = _subreddit_unavailable(exchange)
        if kind is not None:
            return _branch(operation, empty, subreddit_missing, kind, "Reddit subreddit is unavailable")
    if exchange.status == 404 and missing:
        return _branch(operation, empty, missing, FailureKind.NOT_FOUND, "Reddit resource was not found")
    if exchange.status != 200:
        return _branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Reddit rejected HTTP {exchange.status}",
        )
    try:
        value = decode(json.loads(exchange.body, parse_constant=_reject_constant))
    except (ValueError, OverflowError, RecursionError):
        return _branch(
            operation, empty, "invalidResponse", FailureKind.PROTOCOL, "Reddit returned invalid resource JSON"
        )
    return QueryAttempt.branch_result(success, value, Receipt())


def _reject_constant(_: str) -> Never:
    raise ValueError("invalid JSON number")


def _subreddit_unavailable(exchange: Exchange) -> FailureKind | None:
    if exchange.status == 404:
        return FailureKind.NOT_FOUND
    if exchange.status == 403 and any(
        reason in _ACCESS_REASONS for reason in read_error_tokens(exchange.body, ("/reason",))
    ):
        return FailureKind.AUTHORIZATION
    if 300 <= exchange.status < 400:
        try:
            location = unquote(urlsplit(exchange.location).path, errors="strict")
            if location.startswith("/subreddits/search"):
                return FailureKind.NOT_FOUND
        except ValueError:
            return None
    return None


def _page_query(limit: int, after: str, cursor_prefix: str) -> dict[str, str] | None:
    if type(limit) is not int or not 0 <= limit <= 100 or (after and not after.startswith(cursor_prefix)):
        return None
    query = {"raw_json": "1", "limit": str(limit or 25)}
    if after:
        query["after"] = after
    return query


def _bounded_search(query: str, *, byte_limit: bool = False) -> bool:
    try:
        encoded = query.encode()
    except UnicodeEncodeError:
        return False
    return bool(query.strip(_GO_SPACES)) and (len(encoded) if byte_limit else len(query)) <= 512


def _path(path: str, parameters: dict[str, str]) -> str:
    return path + "?" + urlencode(sorted(parameters.items()))


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected object")
    return value


def _text(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected text")
    return value


def _integer(value: Any) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise ValueError("expected integer")
    return value


def _listing(document: Any, maximum: int) -> tuple[list[Any], dict[str, Any]]:
    envelope = _object(document)
    data = _object(envelope.get("data"))
    children = data.get("children")
    if envelope.get("kind") != "Listing" or not isinstance(children, list) or len(children) > maximum:
        raise ValueError("invalid Reddit listing")
    return children, data


def _user_profile(document: Any, expected_name: str) -> UserProfile:
    envelope = _object(document)
    data = _object(envelope.get("data"))
    name, identity = _text(data.get("name")), _text(data.get("id"))
    if (
        envelope.get("kind") != "t2"
        or name.lower() != expected_name.lower()
        or not identity
        or any(character in identity for character in "/?#")
    ):
        raise ValueError("invalid profile")
    return UserProfile(
        name,
        "t2_" + identity,
        _integer(data.get("comment_karma")),
        _integer(data.get("link_karma")),
        _REDDIT_WEB_ORIGIN + "/user/" + quote(name, safe=""),
    )


def _subreddit_about(document: Any, expected_name: str) -> Subreddit:
    envelope = _object(document)
    subreddit = _subreddit(envelope.get("data"))
    if envelope.get("kind") != "t5" or subreddit.name.lower() != expected_name.lower():
        raise ValueError("invalid subreddit")
    return subreddit


def _subreddit(value: Any) -> Subreddit:
    data = _object(value)
    identity, name, path = (_text(data.get(key)) for key in ("name", "display_name", "url"))
    if (
        not identity.startswith("t5_")
        or not name
        or not path.startswith("/r/")
        or any(character in path for character in "\x00\r\n")
    ):
        raise ValueError("invalid subreddit")
    return Subreddit(
        name,
        identity,
        _text(data.get("title")),
        _text(data.get("public_description")),
        _integer(data.get("subscribers")),
        _REDDIT_WEB_ORIGIN + path,
    )


def _subreddit_rules(document: Any) -> SubredditRules:
    raw = _object(document).get("rules")
    if not isinstance(raw, list):
        raise ValueError("missing rules")
    rules: list[SubredditRule] = []
    for entry in raw:
        rule = _object(entry)
        name, kind = _text(rule.get("short_name")), _text(rule.get("kind"))
        if not name or kind not in ("all", "link", "comment"):
            raise ValueError("invalid subreddit rule")
        rules.append(
            SubredditRule(name, _text(rule.get("description")), kind, _text(rule.get("violation_reason")))
        )
    return SubredditRules(tuple(rules))


def _subreddit_page(document: Any, limit: int) -> SubredditPage:
    children, data = _listing(document, limit)
    after = _text(data.get("after"))
    if after and not after.startswith("t5_"):
        raise ValueError("invalid subreddit cursor")
    page: list[Subreddit] = []
    for entry in children:
        child = _object(entry)
        if child.get("kind") != "t5":
            raise ValueError("invalid subreddit item")
        page.append(_subreddit(child.get("data")))
    return SubredditPage(tuple(page), after)


def _comment_page(document: Any, post_id: str, limit: int) -> CommentPage:
    if not isinstance(document, list) or len(document) != 2 or _object(document[0]).get("kind") != "Listing":
        raise ValueError("invalid comments envelope")
    children, _ = _listing(document[1], limit)
    comments: list[Comment] = []
    for entry in children:
        child = _object(entry)
        data = _object(child.get("data") or {})
        identity, parent, permalink = (_text(data.get(field)) for field in ("name", "parent_id", "permalink"))
        author, body, score = _text(data.get("author")), _text(data.get("body")), _integer(data.get("score"))
        if child.get("kind") == "more":
            continue
        if (
            child.get("kind") != "t1"
            or not identity.startswith("t1_")
            or parent != post_id
            or not permalink.startswith("/r/")
        ):
            raise ValueError("invalid top-level comment")
        comments.append(Comment(identity, parent, author, body, _REDDIT_WEB_ORIGIN + permalink, score))
    return CommentPage(tuple(comments))
