# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, DELETE_MESSAGE_DEFINITION, GET_MESSAGE_DEFINITION, LIST_SCHEDULED_POSTS_DEFINITION, LIST_SOCIAL_PROFILES_DEFINITION, SCHEDULE_POST_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import DeleteMessageInput, DeletedMessage, GetMessageInput, ListScheduledPostsInput, ListSocialProfilesInput, OutboundMessage, SchedulePostInput, ScheduledPostReceipt, ScheduledPostsPage, SocialProfilesPage

class Connection:

    __slots__ = ('_list_social_profiles', '_list_scheduled_posts', '_schedule_post', '_get_message', '_delete_message', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_social_profiles: Query[ListSocialProfilesInput, SocialProfilesPage],
        list_scheduled_posts: Query[ListScheduledPostsInput, ScheduledPostsPage],
        schedule_post: Mutation[SchedulePostInput, ScheduledPostReceipt],
        get_message: Query[GetMessageInput, OutboundMessage],
        delete_message: Mutation[DeleteMessageInput, DeletedMessage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_social_profiles is None or list_scheduled_posts is None or schedule_post is None or get_message is None or delete_message is None:
            raise ValueError("Hootsuite connection provider and operations are required")
        if list_social_profiles.definition().operation != LIST_SOCIAL_PROFILES_DEFINITION.operation:
            raise ValueError("Hootsuite connection operation identity differs")
        if list_scheduled_posts.definition().operation != LIST_SCHEDULED_POSTS_DEFINITION.operation:
            raise ValueError("Hootsuite connection operation identity differs")
        if schedule_post.definition().operation != SCHEDULE_POST_DEFINITION.operation:
            raise ValueError("Hootsuite connection operation identity differs")
        if get_message.definition().operation != GET_MESSAGE_DEFINITION.operation:
            raise ValueError("Hootsuite connection operation identity differs")
        if delete_message.definition().operation != DELETE_MESSAGE_DEFINITION.operation:
            raise ValueError("Hootsuite connection operation identity differs")
        self.reference = reference
        self._list_social_profiles = list_social_profiles
        self._list_scheduled_posts = list_scheduled_posts
        self._schedule_post = schedule_post
        self._get_message = get_message
        self._delete_message = delete_message
        self._client = client

    def list_social_profiles(self) -> Query[ListSocialProfilesInput, SocialProfilesPage]:
        return self._list_social_profiles

    def list_scheduled_posts(self) -> Query[ListScheduledPostsInput, ScheduledPostsPage]:
        return self._list_scheduled_posts

    def schedule_post(self) -> Mutation[SchedulePostInput, ScheduledPostReceipt]:
        return self._schedule_post

    def get_message(self) -> Query[GetMessageInput, OutboundMessage]:
        return self._get_message

    def delete_message(self) -> Mutation[DeleteMessageInput, DeletedMessage]:
        return self._delete_message

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "hootsuite.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Hootsuite connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.hootsuite.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Hootsuite client is required")
    return Connection(reference, client.list_social_profiles(), client.list_scheduled_posts(), client.schedule_post(), client.get_message(), client.delete_message(), client)

setattr(new_connection, '__module__', 'dex_connectors.hootsuite.connection')


def new_connection_with_operations(
    list_social_profiles: Query[ListSocialProfilesInput, SocialProfilesPage],
    list_scheduled_posts: Query[ListScheduledPostsInput, ScheduledPostsPage],
    schedule_post: Mutation[SchedulePostInput, ScheduledPostReceipt],
    get_message: Query[GetMessageInput, OutboundMessage],
    delete_message: Mutation[DeleteMessageInput, DeletedMessage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_social_profiles, list_scheduled_posts, schedule_post, get_message, delete_message)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.hootsuite.connection')


class CredentialMaterialError(ValueError):
    "Stored Hootsuite credential material fails the connector credential checks, so no retry can succeed."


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


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Hootsuite stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Hootsuite stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Hootsuite credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Hootsuite credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Hootsuite credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Hootsuite credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Hootsuite credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Hootsuite credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Hootsuite credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Hootsuite credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Hootsuite", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Hootsuite connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Hootsuite project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Hootsuite project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.hootsuite.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Hootsuite configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Hootsuite configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Hootsuite configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Hootsuite configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
