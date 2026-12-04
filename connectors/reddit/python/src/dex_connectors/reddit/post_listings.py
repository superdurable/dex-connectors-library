# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Reddit post listing and search queries."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from typing import Any

from dex_connectors.sdk import Call, QueryAttempt, QueryDefinition

from ._generated import definitions
from .client import Client
from .models import ListedPost, ListSubredditPostsInput, PostPage, SearchPostsInput
from .public_reads import (
    _POST_ID,
    _REDDIT_WEB_ORIGIN,
    _SUBREDDIT_NAME,
    _bounded_search,
    _defect,
    _integer,
    _listing,
    _object,
    _page_query,
    _path,
    _read,
    _text,
)

_TIME_WINDOWS = frozenset({"hour", "day", "week", "month", "year", "all"})
_MAX_SELF_TEXT_BYTES = 4096
_MAX_UNIX_SECOND = 253402300799


class ListSubredditPostsOperation:
    """Read a sorted post page from one or more subreddits."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated post listing Query."""
        return definitions.LIST_SUBREDDIT_POSTS_DEFINITION

    async def invoke(self, call: Call, input: ListSubredditPostsInput) -> QueryAttempt[PostPage]:
        """Read one page and retain its cursor when available."""
        operation = "listSubredditPosts"
        query = _post_page_query(input.limit, input.after)
        sort = input.sort or "new"
        communities = input.subreddit.split("+")
        if (
            query is None
            or len(communities) > 10
            or not all(_SUBREDDIT_NAME.fullmatch(name) for name in communities)
            or sort not in ("new", "hot", "top", "rising")
        ):
            return _defect(operation, PostPage(), "Reddit subreddit listing input is invalid")
        if sort == "top":
            window = input.time_window or "day"
            if window not in _TIME_WINDOWS:
                return _defect(operation, PostPage(), "Reddit time window is invalid")
            query["t"] = window
        elif input.time_window:
            return _defect(operation, PostPage(), "Reddit listing time window applies only to the top sort")
        return await _read(
            self.client,
            call,
            operation,
            PostPage(),
            _path(f"/r/{input.subreddit}/{sort}", query),
            "listed",
            _post_page,
            subreddit_missing="subredditUnavailable",
        )


class SearchPostsOperation:
    """Search posts site-wide or within one subreddit."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated post search Query."""
        return definitions.SEARCH_POSTS_DEFINITION

    async def invoke(self, call: Call, input: SearchPostsInput) -> QueryAttempt[PostPage]:
        """Read one bounded page of posts matching the original search text."""
        operation = "searchPosts"
        query = _post_page_query(input.limit, input.after)
        sort = input.sort or "new"
        window = input.time_window or "all"
        if (
            query is None
            or not _bounded_search(input.query)
            or (input.subreddit and not _SUBREDDIT_NAME.fullmatch(input.subreddit))
            or sort not in ("new", "relevance", "top", "hot", "comments")
            or window not in _TIME_WINDOWS
        ):
            return _defect(operation, PostPage(), "Reddit post search input is invalid")
        query.update(q=input.query, type="link", sort=sort, t=window)
        path = "/search"
        if input.subreddit:
            query["restrict_sr"] = "true"
            path = f"/r/{input.subreddit}/search"
        return await _read(
            self.client,
            call,
            operation,
            PostPage(),
            _path(path, query),
            "searched",
            _post_page,
            subreddit_missing="subredditUnavailable" if input.subreddit else "",
        )


def _post_page_query(limit: int, after: str) -> dict[str, str] | None:
    if after and not _POST_ID.fullmatch(after):
        return None
    return _page_query(limit, after, "t3_")


def _post_page(document: Any) -> PostPage:
    children, data = _listing(document, 100)
    after = _text(data.get("after"))
    if after and not _POST_ID.fullmatch(after):
        raise ValueError("invalid post cursor")
    posts: list[ListedPost] = []
    for entry in children:
        child = _object(entry)
        if child.get("kind") != "t3":
            raise ValueError("expected a post")
        posts.append(_listed_post(_object(child.get("data"))))
    return PostPage(tuple(posts), after)


def _listed_post(data: dict[str, Any]) -> ListedPost:
    identity, title, subreddit, permalink = (
        _text(data.get(field)) for field in ("name", "title", "subreddit", "permalink")
    )
    if (
        not _POST_ID.fullmatch(identity)
        or not title
        or not subreddit
        or not permalink.startswith("/r/")
        or any(char in permalink for char in "\x00\r\n")
    ):
        raise ValueError("invalid listed post")
    created = data.get("created_utc")
    if (
        not isinstance(created, (int, float))
        or isinstance(created, bool)
        or not 0 < created <= _MAX_UNIX_SECOND
    ):
        raise ValueError("invalid post creation timestamp")
    self_text = _text(data.get("selftext")).encode("utf-8")
    is_self = _boolean(data.get("is_self"))
    return ListedPost(
        id=identity,
        title=title,
        subreddit=subreddit,
        author=_text(data.get("author")),
        permalink=_REDDIT_WEB_ORIGIN + permalink,
        link_url=_link_url(is_self, _text(data.get("url"))),
        is_self=is_self,
        self_text=self_text[:_MAX_SELF_TEXT_BYTES].decode("utf-8", errors="ignore"),
        is_self_text_truncated=len(self_text) > _MAX_SELF_TEXT_BYTES,
        score=_integer(data.get("score")),
        comment_count=_integer(data.get("num_comments")),
        created_at=datetime.fromtimestamp(int(created), UTC),
        is_over18=_boolean(data.get("over_18")),
        is_spoiler=_boolean(data.get("spoiler")),
        is_stickied=_boolean(data.get("stickied")),
    )


def _boolean(value: Any) -> bool:
    if value is None:
        return False
    if type(value) is not bool:
        raise ValueError("expected boolean")
    return value


def _link_url(is_self: bool, value: str) -> str:
    if is_self or not value or re.search(r"[\x00-\x20\x7f]", value):
        return ""
    target = _REDDIT_WEB_ORIGIN + value if value.startswith("/") and not value.startswith("//") else value
    parts = re.fullmatch(r"https?://([^/?#]*)([^?#]*)(?:\?[^#]*)?(#.*)?", target, re.IGNORECASE)
    if parts is None:
        return ""
    authority, path, fragment = parts.groups(default="")
    userinfo, _, host = authority.rpartition("@")
    port_start = host.find("]") + 1 if host.startswith("[") else host.rfind(":")
    port = host[port_start:] if 0 < port_start < len(host) else ""
    if not host or (host.startswith("[") and not port_start) or (port and not re.fullmatch(r":[0-9]*", port)):
        return ""
    if not re.fullmatch(r"[A-Za-z0-9\-._:~!$&'()*+,;=%@]*", userinfo):
        return ""
    if re.search(r"""[^A-Za-z0-9\-._~!$&'()*+,;=:[\]<>"%\u0080-\U0010ffff]""", host):
        return ""
    if any(re.search(r"%(?![0-9A-Fa-f]{2})", field) for field in (userinfo, host, path, fragment)):
        return ""
    if re.search(r"%(?!25)[0-7][0-9A-Fa-f]", host):
        return ""
    return target
