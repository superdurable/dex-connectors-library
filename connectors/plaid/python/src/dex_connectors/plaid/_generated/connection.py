# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_ACCOUNTS_DEFINITION, GET_ITEM_DEFINITION, REMOVE_ITEM_DEFINITION
from ..models import AccountsSnapshot, GetAccountsInput, GetItemInput, ItemRemoval, ItemSummary, RemoveItemInput

class Connection:

    __slots__ = ('_get_accounts', '_get_item', '_remove_item', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_accounts: Query[GetAccountsInput, AccountsSnapshot],
        get_item: Query[GetItemInput, ItemSummary],
        remove_item: Mutation[RemoveItemInput, ItemRemoval],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_accounts is None or get_item is None or remove_item is None:
            raise ValueError("Plaid connection provider and operations are required")
        if get_accounts.definition().operation != GET_ACCOUNTS_DEFINITION.operation:
            raise ValueError("Plaid connection operation identity differs")
        if get_item.definition().operation != GET_ITEM_DEFINITION.operation:
            raise ValueError("Plaid connection operation identity differs")
        if remove_item.definition().operation != REMOVE_ITEM_DEFINITION.operation:
            raise ValueError("Plaid connection operation identity differs")
        self.reference = reference
        self._get_accounts = get_accounts
        self._get_item = get_item
        self._remove_item = remove_item
        self._client = client

    def get_accounts(self) -> Query[GetAccountsInput, AccountsSnapshot]:
        return self._get_accounts

    def get_item(self) -> Query[GetItemInput, ItemSummary]:
        return self._get_item

    def remove_item(self) -> Mutation[RemoveItemInput, ItemRemoval]:
        return self._remove_item

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "plaid.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Plaid connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.plaid.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Plaid client is required")
    return Connection(reference, client.get_accounts(), client.get_item(), client.remove_item(), client)

setattr(new_connection, '__module__', 'dex_connectors.plaid.connection')


def new_connection_with_operations(
    get_accounts: Query[GetAccountsInput, AccountsSnapshot],
    get_item: Query[GetItemInput, ItemSummary],
    remove_item: Mutation[RemoveItemInput, ItemRemoval],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_accounts, get_item, remove_item)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.plaid.connection')


class CredentialMaterialError(ValueError):
    "Stored Plaid credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Plaid stored credential does not match the connector credential fields")
        if set(material) - set(('client_id', 'secret', 'access_token')):
            raise CredentialMaterialError("Plaid stored credential does not match the connector credential fields")
        client_id = material.get("client_id")
        if client_id is not None and not (isinstance(client_id, str)):
            raise CredentialMaterialError("Plaid credential client_id has an invalid type")
        secret = material.get("secret")
        if secret is not None and not (isinstance(secret, str)):
            raise CredentialMaterialError("Plaid credential secret has an invalid type")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Plaid credential access_token has an invalid type")
        if not client_id:
            raise CredentialMaterialError("Plaid credential client_id is required")
        if not secret:
            raise CredentialMaterialError("Plaid credential secret is required")
        if not access_token:
            raise CredentialMaterialError("Plaid credential access_token is required")
        return Credentials(SecretString(client_id), SecretString(secret), SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Plaid connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Plaid project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Plaid project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.plaid.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Plaid configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Plaid configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Plaid configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Plaid configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
