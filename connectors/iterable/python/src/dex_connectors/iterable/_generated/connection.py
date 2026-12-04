# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, DELETE_USER_DEFINITION, GET_USER_BY_ID_DEFINITION, GET_USER_DEFINITION, SUBSCRIBE_USER_TO_LIST_DEFINITION, TRACK_EVENT_DEFINITION, UNSUBSCRIBE_USER_FROM_LIST_DEFINITION, UPSERT_USER_DEFINITION
from ..models import DeleteUserInput, GetUserByIDInput, GetUserInput, SubscribeUserToListInput, TrackEventInput, UnsubscribeUserFromListInput, UpsertUserInput, UserIdentity, UserWriteResult

class Connection:

    __slots__ = ('_get_user', '_get_user_by_id', '_track_event', '_subscribe_user_to_list', '_unsubscribe_user_from_list', '_upsert_user', '_delete_user', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_user: Query[GetUserInput, UserIdentity],
        get_user_by_id: Query[GetUserByIDInput, UserIdentity],
        track_event: Mutation[TrackEventInput, UserWriteResult],
        subscribe_user_to_list: Mutation[SubscribeUserToListInput, UserWriteResult],
        unsubscribe_user_from_list: Mutation[UnsubscribeUserFromListInput, UserWriteResult],
        upsert_user: Mutation[UpsertUserInput, UserWriteResult],
        delete_user: Mutation[DeleteUserInput, UserWriteResult],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_user is None or get_user_by_id is None or track_event is None or subscribe_user_to_list is None or unsubscribe_user_from_list is None or upsert_user is None or delete_user is None:
            raise ValueError("Iterable connection provider and operations are required")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("Iterable connection operation identity differs")
        if get_user_by_id.definition().operation != GET_USER_BY_ID_DEFINITION.operation:
            raise ValueError("Iterable connection operation identity differs")
        if track_event.definition().operation != TRACK_EVENT_DEFINITION.operation:
            raise ValueError("Iterable connection operation identity differs")
        if subscribe_user_to_list.definition().operation != SUBSCRIBE_USER_TO_LIST_DEFINITION.operation:
            raise ValueError("Iterable connection operation identity differs")
        if unsubscribe_user_from_list.definition().operation != UNSUBSCRIBE_USER_FROM_LIST_DEFINITION.operation:
            raise ValueError("Iterable connection operation identity differs")
        if upsert_user.definition().operation != UPSERT_USER_DEFINITION.operation:
            raise ValueError("Iterable connection operation identity differs")
        if delete_user.definition().operation != DELETE_USER_DEFINITION.operation:
            raise ValueError("Iterable connection operation identity differs")
        self.reference = reference
        self._get_user = get_user
        self._get_user_by_id = get_user_by_id
        self._track_event = track_event
        self._subscribe_user_to_list = subscribe_user_to_list
        self._unsubscribe_user_from_list = unsubscribe_user_from_list
        self._upsert_user = upsert_user
        self._delete_user = delete_user
        self._client = client

    def get_user(self) -> Query[GetUserInput, UserIdentity]:
        return self._get_user

    def get_user_by_id(self) -> Query[GetUserByIDInput, UserIdentity]:
        return self._get_user_by_id

    def track_event(self) -> Mutation[TrackEventInput, UserWriteResult]:
        return self._track_event

    def subscribe_user_to_list(self) -> Mutation[SubscribeUserToListInput, UserWriteResult]:
        return self._subscribe_user_to_list

    def unsubscribe_user_from_list(self) -> Mutation[UnsubscribeUserFromListInput, UserWriteResult]:
        return self._unsubscribe_user_from_list

    def upsert_user(self) -> Mutation[UpsertUserInput, UserWriteResult]:
        return self._upsert_user

    def delete_user(self) -> Mutation[DeleteUserInput, UserWriteResult]:
        return self._delete_user

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "iterable.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Iterable connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.iterable.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Iterable client is required")
    return Connection(reference, client.get_user(), client.get_user_by_id(), client.track_event(), client.subscribe_user_to_list(), client.unsubscribe_user_from_list(), client.upsert_user(), client.delete_user(), client)

setattr(new_connection, '__module__', 'dex_connectors.iterable.connection')


def new_connection_with_operations(
    get_user: Query[GetUserInput, UserIdentity],
    get_user_by_id: Query[GetUserByIDInput, UserIdentity],
    track_event: Mutation[TrackEventInput, UserWriteResult],
    subscribe_user_to_list: Mutation[SubscribeUserToListInput, UserWriteResult],
    unsubscribe_user_from_list: Mutation[UnsubscribeUserFromListInput, UserWriteResult],
    upsert_user: Mutation[UpsertUserInput, UserWriteResult],
    delete_user: Mutation[DeleteUserInput, UserWriteResult],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_user, get_user_by_id, track_event, subscribe_user_to_list, unsubscribe_user_from_list, upsert_user, delete_user)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.iterable.connection')


class CredentialMaterialError(ValueError):
    "Stored Iterable credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Iterable stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Iterable stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Iterable credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Iterable credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Iterable connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Iterable project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Iterable project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.iterable.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Iterable configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Iterable configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Iterable configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Iterable configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
