# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_POST_DEFINITION, GET_USER_DEFINITION, SEARCH_RECENT_POSTS_DEFINITION
from ..models import GetPostInput, GetUserInput, PostMetadata, PostPage, SearchRecentPostsInput, UserMetadata

class Connection:

    __slots__ = ('_get_post', '_get_user', '_search_recent_posts', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_post: Query[GetPostInput, PostMetadata],
        get_user: Query[GetUserInput, UserMetadata],
        search_recent_posts: Query[SearchRecentPostsInput, PostPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_post is None or get_user is None or search_recent_posts is None:
            raise ValueError("X connection provider and operations are required")
        if get_post.definition().operation != GET_POST_DEFINITION.operation:
            raise ValueError("X connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("X connection operation identity differs")
        if search_recent_posts.definition().operation != SEARCH_RECENT_POSTS_DEFINITION.operation:
            raise ValueError("X connection operation identity differs")
        self.reference = reference
        self._get_post = get_post
        self._get_user = get_user
        self._search_recent_posts = search_recent_posts
        self._client = client

    def get_post(self) -> Query[GetPostInput, PostMetadata]:
        return self._get_post

    def get_user(self) -> Query[GetUserInput, UserMetadata]:
        return self._get_user

    def search_recent_posts(self) -> Query[SearchRecentPostsInput, PostPage]:
        return self._search_recent_posts

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "x_twitter.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("X connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.x_twitter.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("X client is required")
    return Connection(reference, client.get_post(), client.get_user(), client.search_recent_posts(), client)

setattr(new_connection, '__module__', 'dex_connectors.x_twitter.connection')


def new_connection_with_operations(
    get_post: Query[GetPostInput, PostMetadata],
    get_user: Query[GetUserInput, UserMetadata],
    search_recent_posts: Query[SearchRecentPostsInput, PostPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_post, get_user, search_recent_posts)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.x_twitter.connection')


class CredentialMaterialError(ValueError):
    "Stored X credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("X stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("X stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("X credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("X credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("X connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("X project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("X project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.x_twitter.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("X configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("X configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("X configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("X configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
