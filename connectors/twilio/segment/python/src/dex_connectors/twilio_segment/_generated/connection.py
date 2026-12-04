# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_SOURCE_DEFINITION, DELETE_SOURCE_DEFINITION, GET_SOURCE_DEFINITION, LIST_SOURCES_DEFINITION, UPDATE_SOURCE_DEFINITION
from ..models import CreateSourceInput, DeleteSourceInput, DeletedSource, GetSourceInput, ListSourcesInput, SourcePage, SourceProfile, UpdateSourceInput

class Connection:

    __slots__ = ('_create_source', '_delete_source', '_get_source', '_list_sources', '_update_source', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_source: Mutation[CreateSourceInput, SourceProfile],
        delete_source: Mutation[DeleteSourceInput, DeletedSource],
        get_source: Query[GetSourceInput, SourceProfile],
        list_sources: Query[ListSourcesInput, SourcePage],
        update_source: Mutation[UpdateSourceInput, SourceProfile],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_source is None or delete_source is None or get_source is None or list_sources is None or update_source is None:
            raise ValueError("Twilio Segment connection provider and operations are required")
        if create_source.definition().operation != CREATE_SOURCE_DEFINITION.operation:
            raise ValueError("Twilio Segment connection operation identity differs")
        if delete_source.definition().operation != DELETE_SOURCE_DEFINITION.operation:
            raise ValueError("Twilio Segment connection operation identity differs")
        if get_source.definition().operation != GET_SOURCE_DEFINITION.operation:
            raise ValueError("Twilio Segment connection operation identity differs")
        if list_sources.definition().operation != LIST_SOURCES_DEFINITION.operation:
            raise ValueError("Twilio Segment connection operation identity differs")
        if update_source.definition().operation != UPDATE_SOURCE_DEFINITION.operation:
            raise ValueError("Twilio Segment connection operation identity differs")
        self.reference = reference
        self._create_source = create_source
        self._delete_source = delete_source
        self._get_source = get_source
        self._list_sources = list_sources
        self._update_source = update_source
        self._client = client

    def create_source(self) -> Mutation[CreateSourceInput, SourceProfile]:
        return self._create_source

    def delete_source(self) -> Mutation[DeleteSourceInput, DeletedSource]:
        return self._delete_source

    def get_source(self) -> Query[GetSourceInput, SourceProfile]:
        return self._get_source

    def list_sources(self) -> Query[ListSourcesInput, SourcePage]:
        return self._list_sources

    def update_source(self) -> Mutation[UpdateSourceInput, SourceProfile]:
        return self._update_source

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "twilio_segment.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Twilio Segment connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.twilio_segment.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Twilio Segment client is required")
    return Connection(reference, client.create_source(), client.delete_source(), client.get_source(), client.list_sources(), client.update_source(), client)

setattr(new_connection, '__module__', 'dex_connectors.twilio_segment.connection')


def new_connection_with_operations(
    create_source: Mutation[CreateSourceInput, SourceProfile],
    delete_source: Mutation[DeleteSourceInput, DeletedSource],
    get_source: Query[GetSourceInput, SourceProfile],
    list_sources: Query[ListSourcesInput, SourcePage],
    update_source: Mutation[UpdateSourceInput, SourceProfile],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_source, delete_source, get_source, list_sources, update_source)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.twilio_segment.connection')


class CredentialMaterialError(ValueError):
    "Stored Twilio Segment credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Twilio Segment stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Twilio Segment stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Twilio Segment credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Twilio Segment credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Twilio Segment connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Twilio Segment project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Twilio Segment project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.twilio_segment.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Twilio Segment configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Twilio Segment configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Twilio Segment configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Twilio Segment configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
