# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, DELETE_KEY_DEFINITION, GET_INFO_DEFINITION, GET_KEY_DEFINITION, GET_LIST_LENGTH_DEFINITION, LIST_KEYS_DEFINITION, PUBLISH_MESSAGE_DEFINITION, PUSH_LIST_ITEM_DEFINITION, SET_KEY_DEFINITION
from ..models import DatabaseInfo, DeleteKeyInput, GetInfoInput, GetKeyInput, GetListLengthInput, KeyDeletion, KeyList, KeyLookup, KeyWrite, ListKeysInput, ListLength, ListPush, MessagePublication, PublishMessageInput, PushListItemInput, SetKeyInput

class Connection:

    __slots__ = ('_get_key', '_set_key', '_delete_key', '_list_keys', '_get_list_length', '_get_info', '_push_list_item', '_publish_message', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_key: Query[GetKeyInput, KeyLookup],
        set_key: Mutation[SetKeyInput, KeyWrite],
        delete_key: Mutation[DeleteKeyInput, KeyDeletion],
        list_keys: Query[ListKeysInput, KeyList],
        get_list_length: Query[GetListLengthInput, ListLength],
        get_info: Query[GetInfoInput, DatabaseInfo],
        push_list_item: Mutation[PushListItemInput, ListPush],
        publish_message: Mutation[PublishMessageInput, MessagePublication],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_key is None or set_key is None or delete_key is None or list_keys is None or get_list_length is None or get_info is None or push_list_item is None or publish_message is None:
            raise ValueError("Upstash Redis connection provider and operations are required")
        if get_key.definition().operation != GET_KEY_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        if set_key.definition().operation != SET_KEY_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        if delete_key.definition().operation != DELETE_KEY_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        if list_keys.definition().operation != LIST_KEYS_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        if get_list_length.definition().operation != GET_LIST_LENGTH_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        if get_info.definition().operation != GET_INFO_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        if push_list_item.definition().operation != PUSH_LIST_ITEM_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        if publish_message.definition().operation != PUBLISH_MESSAGE_DEFINITION.operation:
            raise ValueError("Upstash Redis connection operation identity differs")
        self.reference = reference
        self._get_key = get_key
        self._set_key = set_key
        self._delete_key = delete_key
        self._list_keys = list_keys
        self._get_list_length = get_list_length
        self._get_info = get_info
        self._push_list_item = push_list_item
        self._publish_message = publish_message
        self._client = client

    def get_key(self) -> Query[GetKeyInput, KeyLookup]:
        return self._get_key

    def set_key(self) -> Mutation[SetKeyInput, KeyWrite]:
        return self._set_key

    def delete_key(self) -> Mutation[DeleteKeyInput, KeyDeletion]:
        return self._delete_key

    def list_keys(self) -> Query[ListKeysInput, KeyList]:
        return self._list_keys

    def get_list_length(self) -> Query[GetListLengthInput, ListLength]:
        return self._get_list_length

    def get_info(self) -> Query[GetInfoInput, DatabaseInfo]:
        return self._get_info

    def push_list_item(self) -> Mutation[PushListItemInput, ListPush]:
        return self._push_list_item

    def publish_message(self) -> Mutation[PublishMessageInput, MessagePublication]:
        return self._publish_message

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "upstash_redis.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Upstash Redis connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.upstash_redis.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Upstash Redis client is required")
    return Connection(reference, client.get_key(), client.set_key(), client.delete_key(), client.list_keys(), client.get_list_length(), client.get_info(), client.push_list_item(), client.publish_message(), client)

setattr(new_connection, '__module__', 'dex_connectors.upstash_redis.connection')


def new_connection_with_operations(
    get_key: Query[GetKeyInput, KeyLookup],
    set_key: Mutation[SetKeyInput, KeyWrite],
    delete_key: Mutation[DeleteKeyInput, KeyDeletion],
    list_keys: Query[ListKeysInput, KeyList],
    get_list_length: Query[GetListLengthInput, ListLength],
    get_info: Query[GetInfoInput, DatabaseInfo],
    push_list_item: Mutation[PushListItemInput, ListPush],
    publish_message: Mutation[PublishMessageInput, MessagePublication],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_key, set_key, delete_key, list_keys, get_list_length, get_info, push_list_item, publish_message)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.upstash_redis.connection')


class CredentialMaterialError(ValueError):
    "Stored Upstash Redis credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Upstash Redis stored credential does not match the connector credential fields")
        if set(material) - set(('rest_token',)):
            raise CredentialMaterialError("Upstash Redis stored credential does not match the connector credential fields")
        rest_token = material.get("rest_token")
        if rest_token is not None and not (isinstance(rest_token, str)):
            raise CredentialMaterialError("Upstash Redis credential rest_token has an invalid type")
        if not rest_token:
            raise CredentialMaterialError("Upstash Redis credential rest_token is required")
        return Credentials(SecretString(rest_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Upstash Redis connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Upstash Redis project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Upstash Redis project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.upstash_redis.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Upstash Redis configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Upstash Redis configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Upstash Redis configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Upstash Redis configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Upstash Redis configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
