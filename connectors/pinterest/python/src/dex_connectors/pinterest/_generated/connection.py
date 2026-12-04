# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_BOARD_DEFINITION, GET_PIN_DEFINITION, LIST_BOARDS_DEFINITION, LIST_BOARD_PINS_DEFINITION, LIST_BOARD_SECTIONS_DEFINITION, LIST_BOARD_SECTION_PINS_DEFINITION, LIST_PINS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import Board, BoardSectionsPage, BoardsPage, GetBoardInput, GetPinInput, ListBoardPinsInput, ListBoardSectionPinsInput, ListBoardSectionsInput, ListBoardsInput, ListPinsInput, Pin, PinsPage

class Connection:

    __slots__ = ('_get_board', '_get_pin', '_list_boards', '_list_board_pins', '_list_board_sections', '_list_board_section_pins', '_list_pins', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_board: Query[GetBoardInput, Board],
        get_pin: Query[GetPinInput, Pin],
        list_boards: Query[ListBoardsInput, BoardsPage],
        list_board_pins: Query[ListBoardPinsInput, PinsPage],
        list_board_sections: Query[ListBoardSectionsInput, BoardSectionsPage],
        list_board_section_pins: Query[ListBoardSectionPinsInput, PinsPage],
        list_pins: Query[ListPinsInput, PinsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_board is None or get_pin is None or list_boards is None or list_board_pins is None or list_board_sections is None or list_board_section_pins is None or list_pins is None:
            raise ValueError("Pinterest connection provider and operations are required")
        if get_board.definition().operation != GET_BOARD_DEFINITION.operation:
            raise ValueError("Pinterest connection operation identity differs")
        if get_pin.definition().operation != GET_PIN_DEFINITION.operation:
            raise ValueError("Pinterest connection operation identity differs")
        if list_boards.definition().operation != LIST_BOARDS_DEFINITION.operation:
            raise ValueError("Pinterest connection operation identity differs")
        if list_board_pins.definition().operation != LIST_BOARD_PINS_DEFINITION.operation:
            raise ValueError("Pinterest connection operation identity differs")
        if list_board_sections.definition().operation != LIST_BOARD_SECTIONS_DEFINITION.operation:
            raise ValueError("Pinterest connection operation identity differs")
        if list_board_section_pins.definition().operation != LIST_BOARD_SECTION_PINS_DEFINITION.operation:
            raise ValueError("Pinterest connection operation identity differs")
        if list_pins.definition().operation != LIST_PINS_DEFINITION.operation:
            raise ValueError("Pinterest connection operation identity differs")
        self.reference = reference
        self._get_board = get_board
        self._get_pin = get_pin
        self._list_boards = list_boards
        self._list_board_pins = list_board_pins
        self._list_board_sections = list_board_sections
        self._list_board_section_pins = list_board_section_pins
        self._list_pins = list_pins
        self._client = client

    def get_board(self) -> Query[GetBoardInput, Board]:
        return self._get_board

    def get_pin(self) -> Query[GetPinInput, Pin]:
        return self._get_pin

    def list_boards(self) -> Query[ListBoardsInput, BoardsPage]:
        return self._list_boards

    def list_board_pins(self) -> Query[ListBoardPinsInput, PinsPage]:
        return self._list_board_pins

    def list_board_sections(self) -> Query[ListBoardSectionsInput, BoardSectionsPage]:
        return self._list_board_sections

    def list_board_section_pins(self) -> Query[ListBoardSectionPinsInput, PinsPage]:
        return self._list_board_section_pins

    def list_pins(self) -> Query[ListPinsInput, PinsPage]:
        return self._list_pins

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "pinterest.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Pinterest connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.pinterest.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Pinterest client is required")
    return Connection(reference, client.get_board(), client.get_pin(), client.list_boards(), client.list_board_pins(), client.list_board_sections(), client.list_board_section_pins(), client.list_pins(), client)

setattr(new_connection, '__module__', 'dex_connectors.pinterest.connection')


def new_connection_with_operations(
    get_board: Query[GetBoardInput, Board],
    get_pin: Query[GetPinInput, Pin],
    list_boards: Query[ListBoardsInput, BoardsPage],
    list_board_pins: Query[ListBoardPinsInput, PinsPage],
    list_board_sections: Query[ListBoardSectionsInput, BoardSectionsPage],
    list_board_section_pins: Query[ListBoardSectionPinsInput, PinsPage],
    list_pins: Query[ListPinsInput, PinsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_board, get_pin, list_boards, list_board_pins, list_board_sections, list_board_section_pins, list_pins)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.pinterest.connection')


class CredentialMaterialError(ValueError):
    "Stored Pinterest credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Pinterest stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Pinterest stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Pinterest credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Pinterest credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Pinterest credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Pinterest credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Pinterest credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Pinterest credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Pinterest credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Pinterest credential refresh_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Pinterest", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Pinterest connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Pinterest project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Pinterest project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.pinterest.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Pinterest configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Pinterest configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Pinterest configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Pinterest configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
