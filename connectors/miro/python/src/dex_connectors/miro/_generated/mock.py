# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import BoardItemMetadata, BoardItemsPage, BoardMember, BoardMembersPage, BoardMetadata, BoardsPage, GetBoardInput, GetBoardItemInput, ListBoardItemsInput, ListBoardMembersInput, ListBoardsInput
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_BOARD_DEFINITION, GET_BOARD_ITEM_DEFINITION, INVALID_RESPONSE, LISTED, LIST_BOARDS_DEFINITION, LIST_BOARD_ITEMS_DEFINITION, LIST_BOARD_MEMBERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_boards_listed(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_boards_listed, '__module__', "dex_connectors.miro.miromock")

def list_boards_provider_rejected(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_boards_provider_rejected, '__module__', "dex_connectors.miro.miromock")

def list_boards_invalid_response(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_boards_invalid_response, '__module__', "dex_connectors.miro.miromock")

def list_boards_defect(value: BoardsPage, failure: Failure | None = None) -> Case[BoardsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_boards_defect, '__module__', "dex_connectors.miro.miromock")

def list_boards_retry(failure: Failure, after_seconds: float = 0) -> Case[BoardsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_boards_retry, '__module__', "dex_connectors.miro.miromock")

def list_boards_listed_default() -> Case[BoardsPage]:
    return Case.branch_result(LISTED, BoardsPage(boards=(BoardMetadata(id='uXjVOD6LSME=', name='Example board'),), offset=0, total=1))

setattr(list_boards_listed_default, '__module__', "dex_connectors.miro.miromock")

def list_board_items_listed(value: BoardItemsPage, failure: Failure | None = None) -> Case[BoardItemsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_board_items_listed, '__module__', "dex_connectors.miro.miromock")

def list_board_items_not_found(value: BoardItemsPage, failure: Failure | None = None) -> Case[BoardItemsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_board_items_not_found, '__module__', "dex_connectors.miro.miromock")

def list_board_items_provider_rejected(value: BoardItemsPage, failure: Failure | None = None) -> Case[BoardItemsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_board_items_provider_rejected, '__module__', "dex_connectors.miro.miromock")

def list_board_items_invalid_response(value: BoardItemsPage, failure: Failure | None = None) -> Case[BoardItemsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_board_items_invalid_response, '__module__', "dex_connectors.miro.miromock")

def list_board_items_defect(value: BoardItemsPage, failure: Failure | None = None) -> Case[BoardItemsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_board_items_defect, '__module__', "dex_connectors.miro.miromock")

def list_board_items_retry(failure: Failure, after_seconds: float = 0) -> Case[BoardItemsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_board_items_retry, '__module__', "dex_connectors.miro.miromock")

def list_board_items_listed_default() -> Case[BoardItemsPage]:
    return Case.branch_result(LISTED, BoardItemsPage(items=(BoardItemMetadata(id='item-1', type='sticky_note'),), cursor=''))

setattr(list_board_items_listed_default, '__module__', "dex_connectors.miro.miromock")

def get_board_item_found(value: BoardItemMetadata, failure: Failure | None = None) -> Case[BoardItemMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_board_item_found, '__module__', "dex_connectors.miro.miromock")

def get_board_item_not_found(value: BoardItemMetadata, failure: Failure | None = None) -> Case[BoardItemMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_board_item_not_found, '__module__', "dex_connectors.miro.miromock")

def get_board_item_provider_rejected(value: BoardItemMetadata, failure: Failure | None = None) -> Case[BoardItemMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_board_item_provider_rejected, '__module__', "dex_connectors.miro.miromock")

def get_board_item_invalid_response(value: BoardItemMetadata, failure: Failure | None = None) -> Case[BoardItemMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_board_item_invalid_response, '__module__', "dex_connectors.miro.miromock")

def get_board_item_defect(value: BoardItemMetadata, failure: Failure | None = None) -> Case[BoardItemMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_board_item_defect, '__module__', "dex_connectors.miro.miromock")

def get_board_item_retry(failure: Failure, after_seconds: float = 0) -> Case[BoardItemMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_board_item_retry, '__module__', "dex_connectors.miro.miromock")

def get_board_item_found_default() -> Case[BoardItemMetadata]:
    return Case.branch_result(FOUND, BoardItemMetadata(id='item-1', type='sticky_note'))

setattr(get_board_item_found_default, '__module__', "dex_connectors.miro.miromock")

def list_board_members_listed(value: BoardMembersPage, failure: Failure | None = None) -> Case[BoardMembersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_board_members_listed, '__module__', "dex_connectors.miro.miromock")

def list_board_members_not_found(value: BoardMembersPage, failure: Failure | None = None) -> Case[BoardMembersPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_board_members_not_found, '__module__', "dex_connectors.miro.miromock")

def list_board_members_provider_rejected(value: BoardMembersPage, failure: Failure | None = None) -> Case[BoardMembersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_board_members_provider_rejected, '__module__', "dex_connectors.miro.miromock")

def list_board_members_invalid_response(value: BoardMembersPage, failure: Failure | None = None) -> Case[BoardMembersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_board_members_invalid_response, '__module__', "dex_connectors.miro.miromock")

def list_board_members_defect(value: BoardMembersPage, failure: Failure | None = None) -> Case[BoardMembersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_board_members_defect, '__module__', "dex_connectors.miro.miromock")

def list_board_members_retry(failure: Failure, after_seconds: float = 0) -> Case[BoardMembersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_board_members_retry, '__module__', "dex_connectors.miro.miromock")

def list_board_members_listed_default() -> Case[BoardMembersPage]:
    return Case.branch_result(LISTED, BoardMembersPage(members=(BoardMember(id='member-1', role='viewer'),), offset=0, total=1))

setattr(list_board_members_listed_default, '__module__', "dex_connectors.miro.miromock")

def get_board_found(value: BoardMetadata, failure: Failure | None = None) -> Case[BoardMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_board_found, '__module__', "dex_connectors.miro.miromock")

def get_board_not_found(value: BoardMetadata, failure: Failure | None = None) -> Case[BoardMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_board_not_found, '__module__', "dex_connectors.miro.miromock")

def get_board_provider_rejected(value: BoardMetadata, failure: Failure | None = None) -> Case[BoardMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_board_provider_rejected, '__module__', "dex_connectors.miro.miromock")

def get_board_invalid_response(value: BoardMetadata, failure: Failure | None = None) -> Case[BoardMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_board_invalid_response, '__module__', "dex_connectors.miro.miromock")

def get_board_defect(value: BoardMetadata, failure: Failure | None = None) -> Case[BoardMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_board_defect, '__module__', "dex_connectors.miro.miromock")

def get_board_retry(failure: Failure, after_seconds: float = 0) -> Case[BoardMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_board_retry, '__module__', "dex_connectors.miro.miromock")

def get_board_found_default() -> Case[BoardMetadata]:
    return Case.branch_result(FOUND, BoardMetadata(id='uXjVOD6LSME=', name='Example board'))

setattr(get_board_found_default, '__module__', "dex_connectors.miro.miromock")


class Mock:

    def __init__(self, connection_name: str = "miro") -> None:
        self.list_boards_script: Query[ListBoardsInput, BoardsPage] = Query(LIST_BOARDS_DEFINITION)
        self.list_boards_script.default(list_boards_listed_default())
        self.list_board_items_script: Query[ListBoardItemsInput, BoardItemsPage] = Query(LIST_BOARD_ITEMS_DEFINITION)
        self.list_board_items_script.default(list_board_items_listed_default())
        self.get_board_item_script: Query[GetBoardItemInput, BoardItemMetadata] = Query(GET_BOARD_ITEM_DEFINITION)
        self.get_board_item_script.default(get_board_item_found_default())
        self.list_board_members_script: Query[ListBoardMembersInput, BoardMembersPage] = Query(LIST_BOARD_MEMBERS_DEFINITION)
        self.list_board_members_script.default(list_board_members_listed_default())
        self.get_board_script: Query[GetBoardInput, BoardMetadata] = Query(GET_BOARD_DEFINITION)
        self.get_board_script.default(get_board_found_default())
        self._connection = new_connection_with_operations(
            list_boards=self.list_boards_script,
            list_board_items=self.list_board_items_script,
            get_board_item=self.get_board_item_script,
            list_board_members=self.list_board_members_script,
            get_board=self.get_board_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.miro.miromock")

__all__ = [
    "Mock",
    "list_boards_listed",
    "list_boards_provider_rejected",
    "list_boards_invalid_response",
    "list_boards_defect",
    "list_boards_retry",
    "list_boards_listed_default",
    "list_board_items_listed",
    "list_board_items_not_found",
    "list_board_items_provider_rejected",
    "list_board_items_invalid_response",
    "list_board_items_defect",
    "list_board_items_retry",
    "list_board_items_listed_default",
    "get_board_item_found",
    "get_board_item_not_found",
    "get_board_item_provider_rejected",
    "get_board_item_invalid_response",
    "get_board_item_defect",
    "get_board_item_retry",
    "get_board_item_found_default",
    "list_board_members_listed",
    "list_board_members_not_found",
    "list_board_members_provider_rejected",
    "list_board_members_invalid_response",
    "list_board_members_defect",
    "list_board_members_retry",
    "list_board_members_listed_default",
    "get_board_found",
    "get_board_not_found",
    "get_board_provider_rejected",
    "get_board_invalid_response",
    "get_board_defect",
    "get_board_retry",
    "get_board_found_default",
]
