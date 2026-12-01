# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_BOARD_DEFINITION, GET_BOARD_ITEM_DEFINITION, LIST_BOARDS_DEFINITION, LIST_BOARD_ITEMS_DEFINITION, LIST_BOARD_MEMBERS_DEFINITION
from ..models import BoardItemMetadata, BoardItemsPage, BoardMembersPage, BoardMetadata, BoardsPage, GetBoardInput, GetBoardItemInput, ListBoardItemsInput, ListBoardMembersInput, ListBoardsInput

class Connection:

    __slots__ = ('_list_boards', '_list_board_items', '_get_board_item', '_list_board_members', '_get_board', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_boards: Query[ListBoardsInput, BoardsPage],
        list_board_items: Query[ListBoardItemsInput, BoardItemsPage],
        get_board_item: Query[GetBoardItemInput, BoardItemMetadata],
        list_board_members: Query[ListBoardMembersInput, BoardMembersPage],
        get_board: Query[GetBoardInput, BoardMetadata],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_boards is None or list_board_items is None or get_board_item is None or list_board_members is None or get_board is None:
            raise ValueError("Miro connection provider and operations are required")
        if list_boards.definition().operation != LIST_BOARDS_DEFINITION.operation:
            raise ValueError("Miro connection operation identity differs")
        if list_board_items.definition().operation != LIST_BOARD_ITEMS_DEFINITION.operation:
            raise ValueError("Miro connection operation identity differs")
        if get_board_item.definition().operation != GET_BOARD_ITEM_DEFINITION.operation:
            raise ValueError("Miro connection operation identity differs")
        if list_board_members.definition().operation != LIST_BOARD_MEMBERS_DEFINITION.operation:
            raise ValueError("Miro connection operation identity differs")
        if get_board.definition().operation != GET_BOARD_DEFINITION.operation:
            raise ValueError("Miro connection operation identity differs")
        self.reference = reference
        self._list_boards = list_boards
        self._list_board_items = list_board_items
        self._get_board_item = get_board_item
        self._list_board_members = list_board_members
        self._get_board = get_board
        self._client = client

    def list_boards(self) -> Query[ListBoardsInput, BoardsPage]:
        return self._list_boards

    def list_board_items(self) -> Query[ListBoardItemsInput, BoardItemsPage]:
        return self._list_board_items

    def get_board_item(self) -> Query[GetBoardItemInput, BoardItemMetadata]:
        return self._get_board_item

    def list_board_members(self) -> Query[ListBoardMembersInput, BoardMembersPage]:
        return self._list_board_members

    def get_board(self) -> Query[GetBoardInput, BoardMetadata]:
        return self._get_board

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "miro.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Miro connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.miro.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Miro client is required")
    return Connection(reference, client.list_boards(), client.list_board_items(), client.get_board_item(), client.list_board_members(), client.get_board(), client)

setattr(new_connection, '__module__', 'dex_connectors.miro.connection')


def new_connection_with_operations(
    list_boards: Query[ListBoardsInput, BoardsPage],
    list_board_items: Query[ListBoardItemsInput, BoardItemsPage],
    get_board_item: Query[GetBoardItemInput, BoardItemMetadata],
    list_board_members: Query[ListBoardMembersInput, BoardMembersPage],
    get_board: Query[GetBoardInput, BoardMetadata],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_boards, list_board_items, get_board_item, list_board_members, get_board)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.miro.connection')


class CredentialMaterialError(ValueError):
    "Stored Miro credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Miro stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("Miro stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Miro credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Miro credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Miro connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Miro project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Miro project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.miro.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Miro configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Miro configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Miro configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Miro configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
