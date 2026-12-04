# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_PAGE_DEFINITION, CREATE_POST_DEFINITION, DELETE_PAGE_DEFINITION, DELETE_POST_DEFINITION, GET_PAGE_DEFINITION, GET_POST_DEFINITION, GET_USER_DEFINITION, LIST_PAGES_DEFINITION, LIST_POSTS_DEFINITION, LIST_USERS_DEFINITION, UPDATE_PAGE_DEFINITION, UPDATE_POST_DEFINITION, UPDATE_USER_DEFINITION
from ..models import CreatePageInput, CreatePostInput, CreatedPost, DeletePageInput, DeletePostInput, GetPageInput, GetPostInput, GetUserInput, ListPagesInput, ListPostsInput, ListUsersInput, Page, PagePage, Post, PostPage, UpdatePageInput, UpdatePostInput, UpdateUserInput, User, UserPage

class Connection:

    __slots__ = ('_create_post', '_get_post', '_list_posts', '_update_post', '_delete_post', '_create_page', '_get_page', '_list_pages', '_update_page', '_delete_page', '_get_user', '_list_users', '_update_user', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_post: Mutation[CreatePostInput, CreatedPost],
        get_post: Query[GetPostInput, Post],
        list_posts: Query[ListPostsInput, PostPage],
        update_post: Mutation[UpdatePostInput, CreatedPost],
        delete_post: Mutation[DeletePostInput, CreatedPost],
        create_page: Mutation[CreatePageInput, Page],
        get_page: Query[GetPageInput, Page],
        list_pages: Query[ListPagesInput, PagePage],
        update_page: Mutation[UpdatePageInput, Page],
        delete_page: Mutation[DeletePageInput, Page],
        get_user: Query[GetUserInput, User],
        list_users: Query[ListUsersInput, UserPage],
        update_user: Mutation[UpdateUserInput, User],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_post is None or get_post is None or list_posts is None or update_post is None or delete_post is None or create_page is None or get_page is None or list_pages is None or update_page is None or delete_page is None or get_user is None or list_users is None or update_user is None:
            raise ValueError("WordPress connection provider and operations are required")
        if create_post.definition().operation != CREATE_POST_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if get_post.definition().operation != GET_POST_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if list_posts.definition().operation != LIST_POSTS_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if update_post.definition().operation != UPDATE_POST_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if delete_post.definition().operation != DELETE_POST_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if create_page.definition().operation != CREATE_PAGE_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if get_page.definition().operation != GET_PAGE_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if list_pages.definition().operation != LIST_PAGES_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if update_page.definition().operation != UPDATE_PAGE_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if delete_page.definition().operation != DELETE_PAGE_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if list_users.definition().operation != LIST_USERS_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        if update_user.definition().operation != UPDATE_USER_DEFINITION.operation:
            raise ValueError("WordPress connection operation identity differs")
        self.reference = reference
        self._create_post = create_post
        self._get_post = get_post
        self._list_posts = list_posts
        self._update_post = update_post
        self._delete_post = delete_post
        self._create_page = create_page
        self._get_page = get_page
        self._list_pages = list_pages
        self._update_page = update_page
        self._delete_page = delete_page
        self._get_user = get_user
        self._list_users = list_users
        self._update_user = update_user
        self._client = client

    def create_post(self) -> Mutation[CreatePostInput, CreatedPost]:
        return self._create_post

    def get_post(self) -> Query[GetPostInput, Post]:
        return self._get_post

    def list_posts(self) -> Query[ListPostsInput, PostPage]:
        return self._list_posts

    def update_post(self) -> Mutation[UpdatePostInput, CreatedPost]:
        return self._update_post

    def delete_post(self) -> Mutation[DeletePostInput, CreatedPost]:
        return self._delete_post

    def create_page(self) -> Mutation[CreatePageInput, Page]:
        return self._create_page

    def get_page(self) -> Query[GetPageInput, Page]:
        return self._get_page

    def list_pages(self) -> Query[ListPagesInput, PagePage]:
        return self._list_pages

    def update_page(self) -> Mutation[UpdatePageInput, Page]:
        return self._update_page

    def delete_page(self) -> Mutation[DeletePageInput, Page]:
        return self._delete_page

    def get_user(self) -> Query[GetUserInput, User]:
        return self._get_user

    def list_users(self) -> Query[ListUsersInput, UserPage]:
        return self._list_users

    def update_user(self) -> Mutation[UpdateUserInput, User]:
        return self._update_user

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "wordpress.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("WordPress connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.wordpress.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("WordPress client is required")
    return Connection(reference, client.create_post(), client.get_post(), client.list_posts(), client.update_post(), client.delete_post(), client.create_page(), client.get_page(), client.list_pages(), client.update_page(), client.delete_page(), client.get_user(), client.list_users(), client.update_user(), client)

setattr(new_connection, '__module__', 'dex_connectors.wordpress.connection')


def new_connection_with_operations(
    create_post: Mutation[CreatePostInput, CreatedPost],
    get_post: Query[GetPostInput, Post],
    list_posts: Query[ListPostsInput, PostPage],
    update_post: Mutation[UpdatePostInput, CreatedPost],
    delete_post: Mutation[DeletePostInput, CreatedPost],
    create_page: Mutation[CreatePageInput, Page],
    get_page: Query[GetPageInput, Page],
    list_pages: Query[ListPagesInput, PagePage],
    update_page: Mutation[UpdatePageInput, Page],
    delete_page: Mutation[DeletePageInput, Page],
    get_user: Query[GetUserInput, User],
    list_users: Query[ListUsersInput, UserPage],
    update_user: Mutation[UpdateUserInput, User],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_post, get_post, list_posts, update_post, delete_post, create_page, get_page, list_pages, update_page, delete_page, get_user, list_users, update_user)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.wordpress.connection')


class CredentialMaterialError(ValueError):
    "Stored WordPress credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("WordPress stored credential does not match the connector credential fields")
        if set(material) - set(('username', 'application_password')):
            raise CredentialMaterialError("WordPress stored credential does not match the connector credential fields")
        username = material.get("username")
        if username is not None and not (isinstance(username, str)):
            raise CredentialMaterialError("WordPress credential username has an invalid type")
        application_password = material.get("application_password")
        if application_password is not None and not (isinstance(application_password, str)):
            raise CredentialMaterialError("WordPress credential application_password has an invalid type")
        if not username:
            raise CredentialMaterialError("WordPress credential username is required")
        if not application_password:
            raise CredentialMaterialError("WordPress credential application_password is required")
        return Credentials(username, SecretString(application_password))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("WordPress connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("WordPress project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("WordPress project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.wordpress.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"siteUrl", "timeout", "maxResponseBytes", "maxPostBytes"}:
        raise ValueError("WordPress configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "siteUrl" in value:
        site_url = value["siteUrl"]
        if not (isinstance(site_url, str)):
            raise ValueError("WordPress configuration siteUrl has an invalid type")
        config_arguments['site_url'] = site_url
    else:
        raise ValueError("WordPress configuration siteUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("WordPress configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("WordPress configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "maxPostBytes" in value:
        max_post_bytes = value["maxPostBytes"]
        if not (type(max_post_bytes) is int):
            raise ValueError("WordPress configuration maxPostBytes has an invalid type")
        config_arguments['max_post_bytes'] = max_post_bytes
    return Config(**config_arguments)
