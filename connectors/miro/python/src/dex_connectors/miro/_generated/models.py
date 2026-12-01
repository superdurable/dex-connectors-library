# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListBoardsInput selects one page of accessible boards.
@dataclass(frozen=True, slots=True)
class ListBoardsInput:
    # Query searches names and descriptions; blank lists all accessible boards.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Offset is the zero-based starting index; zero starts at the first board.
    offset: int = 0
    # Limit is the number of boards per page, from 1 to 50.
    limit: int = 0


setattr(ListBoardsInput, '__module__', 'dex_connectors.miro.models')


# BoardMetadata excludes the board description, policy, owner, and members.
@dataclass(frozen=True, slots=True)
class BoardMetadata:
    # ID is the Miro board ID.
    id: str = ''
    # Name is the board title.
    name: str = ''


setattr(BoardMetadata, '__module__', 'dex_connectors.miro.models')


# BoardsPage contains one Miro board page.
@dataclass(frozen=True, slots=True)
class BoardsPage:
    # Boards contains the returned board identities and names.
    boards: tuple[BoardMetadata, ...] = ()
    # Offset is the zero-based starting index of this page.
    offset: int = 0
    # Total is the provider-reported count of matching boards.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'boards', _replace_nil_slices(self.boards, 1))


BoardsPage.__annotations__['boards'] = tuple[BoardMetadata, ...] | None
BoardsPage.__dataclass_fields__['boards'].type = tuple[BoardMetadata, ...] | None
setattr(BoardsPage, '__module__', 'dex_connectors.miro.models')


# ListBoardItemsInput selects one cursor page of board items.
@dataclass(frozen=True, slots=True)
class ListBoardItemsInput:
    # BoardID is the ID after /board/ in a Miro board URL.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})
    # Cursor is the previous page's cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is the number of items per page, from 10 to 50.
    limit: int = 0


setattr(ListBoardItemsInput, '__module__', 'dex_connectors.miro.models')


# BoardItemMetadata identifies one board item and its visible content.
@dataclass(frozen=True, slots=True)
class BoardItemMetadata:
    # ID is the item's stable Miro ID.
    id: str = ''
    # Type is the provider item type, such as sticky_note or shape.
    type: str = ''
    # Content is text or HTML content when the item exposes it.
    content: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(BoardItemMetadata, '__module__', 'dex_connectors.miro.models')


# BoardItemsPage contains one cursor page of board items.
@dataclass(frozen=True, slots=True)
class BoardItemsPage:
    # Items contains the returned item identities and text content.
    items: tuple[BoardItemMetadata, ...] = ()
    # Cursor is passed to ListBoardItems for the next page; blank ends pagination.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


BoardItemsPage.__annotations__['items'] = tuple[BoardItemMetadata, ...] | None
BoardItemsPage.__dataclass_fields__['items'].type = tuple[BoardItemMetadata, ...] | None
setattr(BoardItemsPage, '__module__', 'dex_connectors.miro.models')


# GetBoardItemInput selects one item from a board.
@dataclass(frozen=True, slots=True)
class GetBoardItemInput:
    # BoardID is the ID after /board/ in a Miro board URL.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})
    # ItemID is the stable ID returned by ListBoardItems.
    item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'itemId'})


setattr(GetBoardItemInput, '__module__', 'dex_connectors.miro.models')


# ListBoardMembersInput selects one page of board members.
@dataclass(frozen=True, slots=True)
class ListBoardMembersInput:
    # BoardID is the ID after /board/ in a Miro board URL.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})
    # Offset is the zero-based starting index; zero starts at the first member.
    offset: int = 0
    # Limit is the number of members per page, from 1 to 50.
    limit: int = 0


setattr(ListBoardMembersInput, '__module__', 'dex_connectors.miro.models')


# BoardMember identifies a board member and their role.
@dataclass(frozen=True, slots=True)
class BoardMember:
    # ID is the stable Miro member ID.
    id: str = ''
    # Role is the member's board role.
    role: str = ''


setattr(BoardMember, '__module__', 'dex_connectors.miro.models')


# BoardMembersPage contains one member page.
@dataclass(frozen=True, slots=True)
class BoardMembersPage:
    # Members contains the returned member identities and roles.
    members: tuple[BoardMember, ...] = ()
    # Offset is the zero-based starting index of this page.
    offset: int = 0
    # Total is the provider-reported count of board members.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'members', _replace_nil_slices(self.members, 1))


BoardMembersPage.__annotations__['members'] = tuple[BoardMember, ...] | None
BoardMembersPage.__dataclass_fields__['members'].type = tuple[BoardMember, ...] | None
setattr(BoardMembersPage, '__module__', 'dex_connectors.miro.models')


# GetBoardInput selects a board by its non-secret ID.
@dataclass(frozen=True, slots=True)
class GetBoardInput:
    # BoardID is the ID after /board/ in a Miro board URL.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})


setattr(GetBoardInput, '__module__', 'dex_connectors.miro.models')
