# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bind X queries and project credentials to a static connection."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated.connection import Connection as _ProjectBinding
from ._generated.connection import new_project_connection as _load_project_connection
from ._generated.definitions import (
    GET_POST_DEFINITION,
    GET_USER_DEFINITION,
    SEARCH_RECENT_POSTS_DEFINITION,
)
from .client import Client
from .models import GetPostInput, GetUserInput, PostMetadata, PostPage, SearchRecentPostsInput, UserMetadata


class Connection:
    """Named X operations shared by Steps. A scripted connection can bind just the queries it uses."""

    __slots__ = ("reference", "_post", "_user", "_search", "_client")

    def __init__(
        self,
        reference: ConnectionRef,
        get_post: Query[GetPostInput, PostMetadata],
        client: Client | _ProjectBinding | None = None,
        *,
        get_user: Query[GetUserInput, UserMetadata] | None = None,
        search_recent_posts: Query[SearchRecentPostsInput, PostPage] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != "x-twitter" or get_post is None:
            raise ValueError("X connection provider and getPost are required")
        for operation, definition in (
            (get_post, GET_POST_DEFINITION),
            (get_user, GET_USER_DEFINITION),
            (search_recent_posts, SEARCH_RECENT_POSTS_DEFINITION),
        ):
            if operation is not None and operation.definition().operation != definition.operation:
                raise ValueError("X connection operation identity differs")
        self.reference = reference
        self._client = client
        self._post = get_post
        self._user = get_user
        self._search = search_recent_posts

    def get_post(self) -> Query[GetPostInput, PostMetadata]:
        """Return the bound Post lookup."""
        return self._post

    def get_user(self) -> Query[GetUserInput, UserMetadata]:
        """Return the user lookup or raise if it was omitted from a scripted connection."""
        if self._user is None:
            raise ValueError("getUser is not bound to this X connection")
        return self._user

    def search_recent_posts(self) -> Query[SearchRecentPostsInput, PostPage]:
        """Return the recent Post search or raise if it was omitted from a scripted connection."""
        if self._search is None:
            raise ValueError("searchRecentPosts is not bound to this X connection")
        return self._search

    async def aclose(self) -> None:
        """Close the provider client associated with this binding."""
        if self._client is not None:
            await self._client.aclose()

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("X connections cannot be serialized")

    def __repr__(self) -> str:
        return "x_twitter.Connection([REDACTED])"


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all X queries to a provider client and reference."""
    if client is None:
        raise ValueError("X client is required")
    return Connection(
        reference,
        client.get_post(),
        client,
        get_user=client.get_user(),
        search_recent_posts=client.search_recent_posts(),
    )


def new_connection_with_operations(
    get_post: Query[GetPostInput, PostMetadata],
    reference: ConnectionRef,
    *,
    get_user: Query[GetUserInput, UserMetadata] | None = None,
    search_recent_posts: Query[SearchRecentPostsInput, PostPage] | None = None,
) -> Connection:
    """Bind scripted X queries. Existing two-argument Post lookup calls remain supported."""
    return Connection(reference, get_post, get_user=get_user, search_recent_posts=search_recent_posts)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load the configured connection and resolve its credentials per provider call."""
    binding = _load_project_connection(project, connection_name, http_client)
    return Connection(
        binding.reference,
        binding.get_post(),
        binding,
        get_user=binding.get_user(),
        search_recent_posts=binding.search_recent_posts(),
    )
