# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_STORY_DEFINITION, DELETE_STORY_DEFINITION, GET_STORY_DEFINITION, SEARCH_STORIES_DEFINITION, UPDATE_STORY_DEFINITION
from ..models import CreateStoryInput, DeleteStoryInput, DeleteStoryOutput, GetStoryInput, SearchStoriesInput, SearchStoriesOutput, StoryMetadata, UpdateStoryInput

class Connection:

    __slots__ = ('_get_story', '_search_stories', '_create_story', '_update_story', '_delete_story', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_story: Query[GetStoryInput, StoryMetadata],
        search_stories: Query[SearchStoriesInput, SearchStoriesOutput],
        create_story: Mutation[CreateStoryInput, StoryMetadata],
        update_story: Mutation[UpdateStoryInput, StoryMetadata],
        delete_story: Mutation[DeleteStoryInput, DeleteStoryOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_story is None or search_stories is None or create_story is None or update_story is None or delete_story is None:
            raise ValueError("Shortcut connection provider and operations are required")
        if get_story.definition().operation != GET_STORY_DEFINITION.operation:
            raise ValueError("Shortcut connection operation identity differs")
        if search_stories.definition().operation != SEARCH_STORIES_DEFINITION.operation:
            raise ValueError("Shortcut connection operation identity differs")
        if create_story.definition().operation != CREATE_STORY_DEFINITION.operation:
            raise ValueError("Shortcut connection operation identity differs")
        if update_story.definition().operation != UPDATE_STORY_DEFINITION.operation:
            raise ValueError("Shortcut connection operation identity differs")
        if delete_story.definition().operation != DELETE_STORY_DEFINITION.operation:
            raise ValueError("Shortcut connection operation identity differs")
        self.reference = reference
        self._get_story = get_story
        self._search_stories = search_stories
        self._create_story = create_story
        self._update_story = update_story
        self._delete_story = delete_story
        self._client = client

    def get_story(self) -> Query[GetStoryInput, StoryMetadata]:
        return self._get_story

    def search_stories(self) -> Query[SearchStoriesInput, SearchStoriesOutput]:
        return self._search_stories

    def create_story(self) -> Mutation[CreateStoryInput, StoryMetadata]:
        return self._create_story

    def update_story(self) -> Mutation[UpdateStoryInput, StoryMetadata]:
        return self._update_story

    def delete_story(self) -> Mutation[DeleteStoryInput, DeleteStoryOutput]:
        return self._delete_story

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "shortcut.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Shortcut connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.shortcut.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Shortcut client is required")
    return Connection(reference, client.get_story(), client.search_stories(), client.create_story(), client.update_story(), client.delete_story(), client)

setattr(new_connection, '__module__', 'dex_connectors.shortcut.connection')


def new_connection_with_operations(
    get_story: Query[GetStoryInput, StoryMetadata],
    search_stories: Query[SearchStoriesInput, SearchStoriesOutput],
    create_story: Mutation[CreateStoryInput, StoryMetadata],
    update_story: Mutation[UpdateStoryInput, StoryMetadata],
    delete_story: Mutation[DeleteStoryInput, DeleteStoryOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_story, search_stories, create_story, update_story, delete_story)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.shortcut.connection')


class CredentialMaterialError(ValueError):
    "Stored Shortcut credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Shortcut stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Shortcut stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Shortcut credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Shortcut credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Shortcut connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Shortcut project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Shortcut project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.shortcut.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Shortcut configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Shortcut configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Shortcut configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Shortcut configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
