# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Pinterest connection and project credential binding."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import new_project_connection as _project_connection
from .client import Client
from .models import (
    Board,
    BoardSectionsPage,
    BoardsPage,
    GetBoardInput,
    GetPinInput,
    ListBoardPinsInput,
    ListBoardSectionPinsInput,
    ListBoardSectionsInput,
    ListBoardsInput,
    ListPinsInput,
    Pin,
    PinsPage,
)


class Connection(_GeneratedConnection):
    """Bind Pinterest Queries, preserving the original positional listPins binding."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        list_pins: Query[ListPinsInput, PinsPage],
        client: Client | None = None,
        *,
        get_board: Query[GetBoardInput, Board] | None = None,
        get_pin: Query[GetPinInput, Pin] | None = None,
        list_boards: Query[ListBoardsInput, BoardsPage] | None = None,
        list_board_pins: Query[ListBoardPinsInput, PinsPage] | None = None,
        list_board_sections: Query[ListBoardSectionsInput, BoardSectionsPage] | None = None,
        list_board_section_pins: Query[ListBoardSectionPinsInput, PinsPage] | None = None,
    ) -> None:
        reference.validate()
        if (
            reference.provider != definitions.CONNECTOR_ID
            or list_pins is None
            or list_pins.definition().operation != definitions.LIST_PINS_DEFINITION.operation
        ):
            raise ValueError("Pinterest connection requires the listPins Query and provider")
        self.reference = reference
        self._client = client
        self._list_pins = list_pins
        if get_board is None and client is not None:
            get_board = client.get_board()
        if get_board is not None:
            if get_board.definition().operation != definitions.GET_BOARD_DEFINITION.operation:
                raise ValueError("incorrect get_board binding")
            self._get_board = get_board
        if get_pin is None and client is not None:
            get_pin = client.get_pin()
        if get_pin is not None:
            if get_pin.definition().operation != definitions.GET_PIN_DEFINITION.operation:
                raise ValueError("incorrect get_pin binding")
            self._get_pin = get_pin
        if list_boards is None and client is not None:
            list_boards = client.list_boards()
        if list_boards is not None:
            if list_boards.definition().operation != definitions.LIST_BOARDS_DEFINITION.operation:
                raise ValueError("incorrect list_boards binding")
            self._list_boards = list_boards
        if list_board_pins is None and client is not None:
            list_board_pins = client.list_board_pins()
        if list_board_pins is not None:
            if list_board_pins.definition().operation != definitions.LIST_BOARD_PINS_DEFINITION.operation:
                raise ValueError("incorrect list_board_pins binding")
            self._list_board_pins = list_board_pins
        if list_board_sections is None and client is not None:
            list_board_sections = client.list_board_sections()
        if list_board_sections is not None:
            if (
                list_board_sections.definition().operation
                != definitions.LIST_BOARD_SECTIONS_DEFINITION.operation
            ):
                raise ValueError("incorrect list_board_sections binding")
            self._list_board_sections = list_board_sections
        if list_board_section_pins is None and client is not None:
            list_board_section_pins = client.list_board_section_pins()
        if list_board_section_pins is not None:
            if (
                list_board_section_pins.definition().operation
                != definitions.LIST_BOARD_SECTION_PINS_DEFINITION.operation
            ):
                raise ValueError("incorrect list_board_section_pins binding")
            self._list_board_section_pins = list_board_section_pins

    def get_board(self) -> Query[GetBoardInput, Board]:
        """Return the GetBoard Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_get_board"):
            raise ValueError("get_board is not bound to this Pinterest connection")
        return super().get_board()

    def get_pin(self) -> Query[GetPinInput, Pin]:
        """Return the GetPin Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_get_pin"):
            raise ValueError("get_pin is not bound to this Pinterest connection")
        return super().get_pin()

    def list_boards(self) -> Query[ListBoardsInput, BoardsPage]:
        """Return the ListBoards Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_list_boards"):
            raise ValueError("list_boards is not bound to this Pinterest connection")
        return super().list_boards()

    def list_board_pins(self) -> Query[ListBoardPinsInput, PinsPage]:
        """Return the ListBoardPins Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_list_board_pins"):
            raise ValueError("list_board_pins is not bound to this Pinterest connection")
        return super().list_board_pins()

    def list_board_sections(self) -> Query[ListBoardSectionsInput, BoardSectionsPage]:
        """Return the ListBoardSections Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_list_board_sections"):
            raise ValueError("list_board_sections is not bound to this Pinterest connection")
        return super().list_board_sections()

    def list_board_section_pins(self) -> Query[ListBoardSectionPinsInput, PinsPage]:
        """Return the ListBoardSectionPins Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_list_board_section_pins"):
            raise ValueError("list_board_section_pins is not bound to this Pinterest connection")
        return super().list_board_section_pins()


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all Pinterest Queries and close their client when the connection closes."""
    if client is None:
        raise ValueError("Pinterest client is required")
    return Connection(reference, client.list_pins(), client)


def new_connection_with_operations(
    list_pins: Query[ListPinsInput, PinsPage],
    reference: ConnectionRef,
    *,
    get_board: Query[GetBoardInput, Board] | None = None,
    get_pin: Query[GetPinInput, Pin] | None = None,
    list_boards: Query[ListBoardsInput, BoardsPage] | None = None,
    list_board_pins: Query[ListBoardPinsInput, PinsPage] | None = None,
    list_board_sections: Query[ListBoardSectionsInput, BoardSectionsPage] | None = None,
    list_board_section_pins: Query[ListBoardSectionPinsInput, PinsPage] | None = None,
) -> Connection:
    """Bind supplied Queries. Only the original listPins binding is required."""
    return Connection(
        reference,
        list_pins,
        get_board=get_board,
        get_pin=get_pin,
        list_boards=list_boards,
        list_board_pins=list_board_pins,
        list_board_sections=list_board_sections,
        list_board_section_pins=list_board_section_pins,
    )


class _ProjectConnection(Connection):
    def __init__(self, bound: _GeneratedConnection) -> None:
        super().__init__(
            bound.reference,
            bound.list_pins(),
            get_board=bound.get_board(),
            get_pin=bound.get_pin(),
            list_boards=bound.list_boards(),
            list_board_pins=bound.list_board_pins(),
            list_board_sections=bound.list_board_sections(),
            list_board_section_pins=bound.list_board_section_pins(),
        )
        self._bound = bound

    async def aclose(self) -> None:
        await self._bound.aclose()


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind the Queries and renewable credentials of a named Dex Web connection."""
    return _ProjectConnection(_project_connection(project, connection_name, http_client))
