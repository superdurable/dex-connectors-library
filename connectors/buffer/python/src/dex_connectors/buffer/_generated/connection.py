# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_IDEA_DEFINITION, CREATE_POST_DEFINITION, CREATE_SCHEDULED_POST_DEFINITION, DELETE_POST_DEFINITION, EDIT_POST_DEFINITION, GET_CHANNEL_DEFINITION, GET_POST_DEFINITION, LIST_CHANNELS_DEFINITION, LIST_IDEAS_DEFINITION, LIST_ORGANIZATIONS_DEFINITION, LIST_POSTS_DEFINITION, PUBLISH_POST_NOW_DEFINITION
from ..models import ChannelProfile, ChannelsList, CreateIdeaInput, CreatePostInput, CreateScheduledPostInput, DeletePostInput, EditPostInput, GetChannelInput, GetPostInput, IdeaProfile, IdeasPage, ListChannelsInput, ListIdeasInput, ListOrganizationsInput, ListPostsInput, OrganizationsList, PostDeleteResult, PostProfile, PostsList, PublishPostNowInput

class Connection:

    __slots__ = ('_create_idea', '_list_ideas', '_list_organizations', '_list_channels', '_get_post', '_list_posts', '_create_post', '_create_scheduled_post', '_publish_post_now', '_edit_post', '_delete_post', '_get_channel', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_idea: Mutation[CreateIdeaInput, IdeaProfile],
        list_ideas: Query[ListIdeasInput, IdeasPage],
        list_organizations: Query[ListOrganizationsInput, OrganizationsList],
        list_channels: Query[ListChannelsInput, ChannelsList],
        get_post: Query[GetPostInput, PostProfile],
        list_posts: Query[ListPostsInput, PostsList],
        create_post: Mutation[CreatePostInput, PostProfile],
        create_scheduled_post: Mutation[CreateScheduledPostInput, PostProfile],
        publish_post_now: Mutation[PublishPostNowInput, PostProfile],
        edit_post: Mutation[EditPostInput, PostProfile],
        delete_post: Mutation[DeletePostInput, PostDeleteResult],
        get_channel: Query[GetChannelInput, ChannelProfile],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_idea is None or list_ideas is None or list_organizations is None or list_channels is None or get_post is None or list_posts is None or create_post is None or create_scheduled_post is None or publish_post_now is None or edit_post is None or delete_post is None or get_channel is None:
            raise ValueError("Buffer connection provider and operations are required")
        if create_idea.definition().operation != CREATE_IDEA_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if list_ideas.definition().operation != LIST_IDEAS_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if list_organizations.definition().operation != LIST_ORGANIZATIONS_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if list_channels.definition().operation != LIST_CHANNELS_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if get_post.definition().operation != GET_POST_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if list_posts.definition().operation != LIST_POSTS_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if create_post.definition().operation != CREATE_POST_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if create_scheduled_post.definition().operation != CREATE_SCHEDULED_POST_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if publish_post_now.definition().operation != PUBLISH_POST_NOW_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if edit_post.definition().operation != EDIT_POST_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if delete_post.definition().operation != DELETE_POST_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        if get_channel.definition().operation != GET_CHANNEL_DEFINITION.operation:
            raise ValueError("Buffer connection operation identity differs")
        self.reference = reference
        self._create_idea = create_idea
        self._list_ideas = list_ideas
        self._list_organizations = list_organizations
        self._list_channels = list_channels
        self._get_post = get_post
        self._list_posts = list_posts
        self._create_post = create_post
        self._create_scheduled_post = create_scheduled_post
        self._publish_post_now = publish_post_now
        self._edit_post = edit_post
        self._delete_post = delete_post
        self._get_channel = get_channel
        self._client = client

    def create_idea(self) -> Mutation[CreateIdeaInput, IdeaProfile]:
        return self._create_idea

    def list_ideas(self) -> Query[ListIdeasInput, IdeasPage]:
        return self._list_ideas

    def list_organizations(self) -> Query[ListOrganizationsInput, OrganizationsList]:
        return self._list_organizations

    def list_channels(self) -> Query[ListChannelsInput, ChannelsList]:
        return self._list_channels

    def get_post(self) -> Query[GetPostInput, PostProfile]:
        return self._get_post

    def list_posts(self) -> Query[ListPostsInput, PostsList]:
        return self._list_posts

    def create_post(self) -> Mutation[CreatePostInput, PostProfile]:
        return self._create_post

    def create_scheduled_post(self) -> Mutation[CreateScheduledPostInput, PostProfile]:
        return self._create_scheduled_post

    def publish_post_now(self) -> Mutation[PublishPostNowInput, PostProfile]:
        return self._publish_post_now

    def edit_post(self) -> Mutation[EditPostInput, PostProfile]:
        return self._edit_post

    def delete_post(self) -> Mutation[DeletePostInput, PostDeleteResult]:
        return self._delete_post

    def get_channel(self) -> Query[GetChannelInput, ChannelProfile]:
        return self._get_channel

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "buffer.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Buffer connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.buffer.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Buffer client is required")
    return Connection(reference, client.create_idea(), client.list_ideas(), client.list_organizations(), client.list_channels(), client.get_post(), client.list_posts(), client.create_post(), client.create_scheduled_post(), client.publish_post_now(), client.edit_post(), client.delete_post(), client.get_channel(), client)

setattr(new_connection, '__module__', 'dex_connectors.buffer.connection')


def new_connection_with_operations(
    create_idea: Mutation[CreateIdeaInput, IdeaProfile],
    list_ideas: Query[ListIdeasInput, IdeasPage],
    list_organizations: Query[ListOrganizationsInput, OrganizationsList],
    list_channels: Query[ListChannelsInput, ChannelsList],
    get_post: Query[GetPostInput, PostProfile],
    list_posts: Query[ListPostsInput, PostsList],
    create_post: Mutation[CreatePostInput, PostProfile],
    create_scheduled_post: Mutation[CreateScheduledPostInput, PostProfile],
    publish_post_now: Mutation[PublishPostNowInput, PostProfile],
    edit_post: Mutation[EditPostInput, PostProfile],
    delete_post: Mutation[DeletePostInput, PostDeleteResult],
    get_channel: Query[GetChannelInput, ChannelProfile],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_idea, list_ideas, list_organizations, list_channels, get_post, list_posts, create_post, create_scheduled_post, publish_post_now, edit_post, delete_post, get_channel)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.buffer.connection')


class CredentialMaterialError(ValueError):
    "Stored Buffer credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Buffer stored credential does not match the connector credential fields")
        if set(material) - set(('apiKey',)):
            raise CredentialMaterialError("Buffer stored credential does not match the connector credential fields")
        api_key = material.get("apiKey")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Buffer credential apiKey has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Buffer credential apiKey is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Buffer connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Buffer project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Buffer project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.buffer.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Buffer configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Buffer configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Buffer configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Buffer configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
