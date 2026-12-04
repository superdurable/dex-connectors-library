# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_EVENT_DEFINITION, GET_PROFILE_DEFINITION, LIST_PROFILES_DEFINITION
from ..models import CreateEventInput, EventAcceptance, GetProfileInput, ListProfilesInput, Profile, ProfilesPage

class Connection:

    __slots__ = ('_create_event', '_get_profile', '_list_profiles', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_event: Mutation[CreateEventInput, EventAcceptance],
        get_profile: Query[GetProfileInput, Profile],
        list_profiles: Query[ListProfilesInput, ProfilesPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_event is None or get_profile is None or list_profiles is None:
            raise ValueError("Klaviyo connection provider and operations are required")
        if create_event.definition().operation != CREATE_EVENT_DEFINITION.operation:
            raise ValueError("Klaviyo connection operation identity differs")
        if get_profile.definition().operation != GET_PROFILE_DEFINITION.operation:
            raise ValueError("Klaviyo connection operation identity differs")
        if list_profiles.definition().operation != LIST_PROFILES_DEFINITION.operation:
            raise ValueError("Klaviyo connection operation identity differs")
        self.reference = reference
        self._create_event = create_event
        self._get_profile = get_profile
        self._list_profiles = list_profiles
        self._client = client

    def create_event(self) -> Mutation[CreateEventInput, EventAcceptance]:
        return self._create_event

    def get_profile(self) -> Query[GetProfileInput, Profile]:
        return self._get_profile

    def list_profiles(self) -> Query[ListProfilesInput, ProfilesPage]:
        return self._list_profiles

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "klaviyo.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Klaviyo connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.klaviyo.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Klaviyo client is required")
    return Connection(reference, client.create_event(), client.get_profile(), client.list_profiles(), client)

setattr(new_connection, '__module__', 'dex_connectors.klaviyo.connection')


def new_connection_with_operations(
    create_event: Mutation[CreateEventInput, EventAcceptance],
    get_profile: Query[GetProfileInput, Profile],
    list_profiles: Query[ListProfilesInput, ProfilesPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_event, get_profile, list_profiles)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.klaviyo.connection')


class CredentialMaterialError(ValueError):
    "Stored Klaviyo credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Klaviyo stored credential does not match the connector credential fields")
        if set(material) - set(('private_api_key',)):
            raise CredentialMaterialError("Klaviyo stored credential does not match the connector credential fields")
        private_api_key = material.get("private_api_key")
        if private_api_key is not None and not (isinstance(private_api_key, str)):
            raise CredentialMaterialError("Klaviyo credential private_api_key has an invalid type")
        if not private_api_key:
            raise CredentialMaterialError("Klaviyo credential private_api_key is required")
        return Credentials(SecretString(private_api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Klaviyo connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Klaviyo project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Klaviyo project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.klaviyo.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Klaviyo configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Klaviyo configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Klaviyo configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Klaviyo configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
