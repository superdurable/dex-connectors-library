# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Board, BoardSection, BoardSectionsPage, BoardsPage, GetBoardInput, GetPinInput, ListBoardPinsInput, ListBoardSectionPinsInput, ListBoardSectionsInput, ListBoardsInput, ListPinsInput, Pin, PinsPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_BOARD_DEFINITION, GET_PIN_DEFINITION, INVALID_RESPONSE, LISTED, LIST_BOARDS_DEFINITION, LIST_BOARD_PINS_DEFINITION, LIST_BOARD_SECTIONS_DEFINITION, LIST_BOARD_SECTION_PINS_DEFINITION, LIST_PINS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_board_found(value: Board, failure: Failure | None = None) -> Case[Board]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_board_found, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_board_not_found(value: Board, failure: Failure | None = None) -> Case[Board]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_board_not_found, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_board_provider_rejected(value: Board, failure: Failure | None = None) -> Case[Board]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_board_provider_rejected, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_board_invalid_response(value: Board, failure: Failure | None = None) -> Case[Board]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_board_invalid_response, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_board_defect(value: Board, failure: Failure | None = None) -> Case[Board]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_board_defect, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_board_retry(failure: Failure, after_seconds: float = 0) -> Case[Board]:
    return Case.retry(failure, after_seconds)

setattr(get_board_retry, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_board_found_default() -> Case[Board]:
    return Case.branch_result(FOUND, Board(id='987654321', name='Example Board'))

setattr(get_board_found_default, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_pin_found(value: Pin, failure: Failure | None = None) -> Case[Pin]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_pin_found, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_pin_not_found(value: Pin, failure: Failure | None = None) -> Case[Pin]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_pin_not_found, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_pin_provider_rejected(value: Pin, failure: Failure | None = None) -> Case[Pin]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_pin_provider_rejected, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_pin_invalid_response(value: Pin, failure: Failure | None = None) -> Case[Pin]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_pin_invalid_response, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_pin_defect(value: Pin, failure: Failure | None = None) -> Case[Pin]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_pin_defect, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_pin_retry(failure: Failure, after_seconds: float = 0) -> Case[Pin]:
    return Case.retry(failure, after_seconds)

setattr(get_pin_retry, '__module__', "dex_connectors.pinterest.pinterestmock")

def get_pin_found_default() -> Case[Pin]:
    return Case.branch_result(FOUND, Pin(id='123456789', board_id='987654321', title='Example Pin'))

setattr(get_pin_found_default, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_boards_listed(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_boards_listed, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_boards_provider_rejected(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_boards_provider_rejected, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_boards_invalid_response(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_boards_invalid_response, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_boards_defect(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_boards_defect, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_boards_retry(failure: Failure, after_seconds: float = 0) -> Case[BoardsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_boards_retry, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_boards_listed_default() -> Case[BoardsPage]:
    return Case.branch_result(LISTED, BoardsPage(boards=(Board(id='987654321', name='Example Board'),), next_bookmark=''))

setattr(list_boards_listed_default, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_pins_listed(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_board_pins_listed, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_pins_provider_rejected(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_board_pins_provider_rejected, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_pins_invalid_response(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_board_pins_invalid_response, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_pins_defect(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_board_pins_defect, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_pins_retry(failure: Failure, after_seconds: float = 0) -> Case[PinsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_board_pins_retry, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_pins_listed_default() -> Case[PinsPage]:
    return Case.branch_result(LISTED, PinsPage(pins=(Pin(id='123456789', board_id='987654321', title='Example Pin'),), next_bookmark=''))

setattr(list_board_pins_listed_default, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_sections_listed(value: BoardSectionsPage, failure: Failure | None = None) -> Case[BoardSectionsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_board_sections_listed, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_sections_provider_rejected(value: BoardSectionsPage, failure: Failure | None = None) -> Case[BoardSectionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_board_sections_provider_rejected, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_sections_invalid_response(value: BoardSectionsPage, failure: Failure | None = None) -> Case[BoardSectionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_board_sections_invalid_response, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_sections_defect(value: BoardSectionsPage, failure: Failure | None = None) -> Case[BoardSectionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_board_sections_defect, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_sections_retry(failure: Failure, after_seconds: float = 0) -> Case[BoardSectionsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_board_sections_retry, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_sections_listed_default() -> Case[BoardSectionsPage]:
    return Case.branch_result(LISTED, BoardSectionsPage(sections=(BoardSection(id='112233445', name='Saved Ideas'),), next_bookmark=''))

setattr(list_board_sections_listed_default, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_section_pins_listed(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_board_section_pins_listed, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_section_pins_provider_rejected(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_board_section_pins_provider_rejected, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_section_pins_invalid_response(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_board_section_pins_invalid_response, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_section_pins_defect(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_board_section_pins_defect, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_section_pins_retry(failure: Failure, after_seconds: float = 0) -> Case[PinsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_board_section_pins_retry, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_board_section_pins_listed_default() -> Case[PinsPage]:
    return Case.branch_result(LISTED, PinsPage(pins=(Pin(id='123456789', board_id='987654321', title='Example Pin'),), next_bookmark=''))

setattr(list_board_section_pins_listed_default, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_pins_listed(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_pins_listed, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_pins_provider_rejected(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_pins_provider_rejected, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_pins_invalid_response(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_pins_invalid_response, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_pins_defect(value: PinsPage, failure: Failure | None = None) -> Case[PinsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_pins_defect, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_pins_retry(failure: Failure, after_seconds: float = 0) -> Case[PinsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_pins_retry, '__module__', "dex_connectors.pinterest.pinterestmock")

def list_pins_listed_default() -> Case[PinsPage]:
    return Case.branch_result(LISTED, PinsPage(pins=(Pin(id='123456789', board_id='987654321', title='Example Pin'),), next_bookmark=''))

setattr(list_pins_listed_default, '__module__', "dex_connectors.pinterest.pinterestmock")


class Mock:

    def __init__(self, connection_name: str = "pinterest") -> None:
        self.get_board_script: Query[GetBoardInput, Board] = Query(GET_BOARD_DEFINITION)
        self.get_board_script.default(get_board_found_default())
        self.get_pin_script: Query[GetPinInput, Pin] = Query(GET_PIN_DEFINITION)
        self.get_pin_script.default(get_pin_found_default())
        self.list_boards_script: Query[ListBoardsInput, BoardsPage] = Query(LIST_BOARDS_DEFINITION)
        self.list_boards_script.default(list_boards_listed_default())
        self.list_board_pins_script: Query[ListBoardPinsInput, PinsPage] = Query(LIST_BOARD_PINS_DEFINITION)
        self.list_board_pins_script.default(list_board_pins_listed_default())
        self.list_board_sections_script: Query[ListBoardSectionsInput, BoardSectionsPage] = Query(LIST_BOARD_SECTIONS_DEFINITION)
        self.list_board_sections_script.default(list_board_sections_listed_default())
        self.list_board_section_pins_script: Query[ListBoardSectionPinsInput, PinsPage] = Query(LIST_BOARD_SECTION_PINS_DEFINITION)
        self.list_board_section_pins_script.default(list_board_section_pins_listed_default())
        self.list_pins_script: Query[ListPinsInput, PinsPage] = Query(LIST_PINS_DEFINITION)
        self.list_pins_script.default(list_pins_listed_default())
        self._connection = new_connection_with_operations(
            get_board=self.get_board_script,
            get_pin=self.get_pin_script,
            list_boards=self.list_boards_script,
            list_board_pins=self.list_board_pins_script,
            list_board_sections=self.list_board_sections_script,
            list_board_section_pins=self.list_board_section_pins_script,
            list_pins=self.list_pins_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.pinterest.pinterestmock")

__all__ = [
    "Mock",
    "get_board_found",
    "get_board_not_found",
    "get_board_provider_rejected",
    "get_board_invalid_response",
    "get_board_defect",
    "get_board_retry",
    "get_board_found_default",
    "get_pin_found",
    "get_pin_not_found",
    "get_pin_provider_rejected",
    "get_pin_invalid_response",
    "get_pin_defect",
    "get_pin_retry",
    "get_pin_found_default",
    "list_boards_listed",
    "list_boards_provider_rejected",
    "list_boards_invalid_response",
    "list_boards_defect",
    "list_boards_retry",
    "list_boards_listed_default",
    "list_board_pins_listed",
    "list_board_pins_provider_rejected",
    "list_board_pins_invalid_response",
    "list_board_pins_defect",
    "list_board_pins_retry",
    "list_board_pins_listed_default",
    "list_board_sections_listed",
    "list_board_sections_provider_rejected",
    "list_board_sections_invalid_response",
    "list_board_sections_defect",
    "list_board_sections_retry",
    "list_board_sections_listed_default",
    "list_board_section_pins_listed",
    "list_board_section_pins_provider_rejected",
    "list_board_section_pins_invalid_response",
    "list_board_section_pins_defect",
    "list_board_section_pins_retry",
    "list_board_section_pins_listed_default",
    "list_pins_listed",
    "list_pins_provider_rejected",
    "list_pins_invalid_response",
    "list_pins_defect",
    "list_pins_retry",
    "list_pins_listed_default",
]
