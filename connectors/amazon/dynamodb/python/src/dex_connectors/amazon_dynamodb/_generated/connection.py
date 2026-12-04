# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, DELETE_ITEM_DEFINITION, GET_ITEM_DEFINITION, PUT_ITEM_DEFINITION, SCAN_ITEMS_DEFINITION, UPDATE_ITEM_DEFINITION
from ..models import DeleteItemInput, GetItemInput, ItemPage, ItemResult, ItemWriteResult, PutItemInput, ScanItemsInput, UpdateItemInput

class Connection:

    __slots__ = ('_get_item', '_put_item', '_update_item', '_delete_item', '_scan_items', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_item: Query[GetItemInput, ItemResult],
        put_item: Mutation[PutItemInput, ItemWriteResult],
        update_item: Mutation[UpdateItemInput, ItemWriteResult],
        delete_item: Mutation[DeleteItemInput, ItemWriteResult],
        scan_items: Query[ScanItemsInput, ItemPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_item is None or put_item is None or update_item is None or delete_item is None or scan_items is None:
            raise ValueError("Amazon DynamoDB connection provider and operations are required")
        if get_item.definition().operation != GET_ITEM_DEFINITION.operation:
            raise ValueError("Amazon DynamoDB connection operation identity differs")
        if put_item.definition().operation != PUT_ITEM_DEFINITION.operation:
            raise ValueError("Amazon DynamoDB connection operation identity differs")
        if update_item.definition().operation != UPDATE_ITEM_DEFINITION.operation:
            raise ValueError("Amazon DynamoDB connection operation identity differs")
        if delete_item.definition().operation != DELETE_ITEM_DEFINITION.operation:
            raise ValueError("Amazon DynamoDB connection operation identity differs")
        if scan_items.definition().operation != SCAN_ITEMS_DEFINITION.operation:
            raise ValueError("Amazon DynamoDB connection operation identity differs")
        self.reference = reference
        self._get_item = get_item
        self._put_item = put_item
        self._update_item = update_item
        self._delete_item = delete_item
        self._scan_items = scan_items
        self._client = client

    def get_item(self) -> Query[GetItemInput, ItemResult]:
        return self._get_item

    def put_item(self) -> Mutation[PutItemInput, ItemWriteResult]:
        return self._put_item

    def update_item(self) -> Mutation[UpdateItemInput, ItemWriteResult]:
        return self._update_item

    def delete_item(self) -> Mutation[DeleteItemInput, ItemWriteResult]:
        return self._delete_item

    def scan_items(self) -> Query[ScanItemsInput, ItemPage]:
        return self._scan_items

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "amazon_dynamodb.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Amazon DynamoDB connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.amazon_dynamodb.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Amazon DynamoDB client is required")
    return Connection(reference, client.get_item(), client.put_item(), client.update_item(), client.delete_item(), client.scan_items(), client)

setattr(new_connection, '__module__', 'dex_connectors.amazon_dynamodb.connection')


def new_connection_with_operations(
    get_item: Query[GetItemInput, ItemResult],
    put_item: Mutation[PutItemInput, ItemWriteResult],
    update_item: Mutation[UpdateItemInput, ItemWriteResult],
    delete_item: Mutation[DeleteItemInput, ItemWriteResult],
    scan_items: Query[ScanItemsInput, ItemPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_item, put_item, update_item, delete_item, scan_items)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.amazon_dynamodb.connection')


class CredentialMaterialError(ValueError):
    "Stored Amazon DynamoDB credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Amazon DynamoDB stored credential does not match the connector credential fields")
        if set(material) - set(('access_key_id', 'secret_access_key', 'session_token')):
            raise CredentialMaterialError("Amazon DynamoDB stored credential does not match the connector credential fields")
        access_key_id = material.get("access_key_id")
        if access_key_id is not None and not (isinstance(access_key_id, str)):
            raise CredentialMaterialError("Amazon DynamoDB credential access_key_id has an invalid type")
        secret_access_key = material.get("secret_access_key")
        if secret_access_key is not None and not (isinstance(secret_access_key, str)):
            raise CredentialMaterialError("Amazon DynamoDB credential secret_access_key has an invalid type")
        session_token = material.get("session_token")
        if session_token is not None and not (isinstance(session_token, str)):
            raise CredentialMaterialError("Amazon DynamoDB credential session_token has an invalid type")
        if not access_key_id:
            raise CredentialMaterialError("Amazon DynamoDB credential access_key_id is required")
        if not secret_access_key:
            raise CredentialMaterialError("Amazon DynamoDB credential secret_access_key is required")
        return Credentials(SecretString(access_key_id), SecretString(secret_access_key), SecretString(session_token or ''))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Amazon DynamoDB connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Amazon DynamoDB project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Amazon DynamoDB project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.amazon_dynamodb.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"region", "endpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Amazon DynamoDB configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "region" in value and value["region"] != '':
        region = value["region"]
        if not (isinstance(region, str)):
            raise ValueError("Amazon DynamoDB configuration region has an invalid type")
        config_arguments['region'] = region
    if "endpoint" in value and value["endpoint"] != '':
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Amazon DynamoDB configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    else:
        config_arguments['endpoint'] = ''
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Amazon DynamoDB configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Amazon DynamoDB configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
