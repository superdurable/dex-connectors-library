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


# GetBoardInput identifies one board available to the authorized account.
@dataclass(frozen=True, slots=True)
class GetBoardInput:
    # BoardID is the numeric Pinterest board ID; blank is invalid.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})


setattr(GetBoardInput, '__module__', 'dex_connectors.pinterest.models')


# Board is an owned Pinterest board's stable identity and display name.
@dataclass(frozen=True, slots=True)
class Board:
    # ID is the provider's numeric board ID.
    id: str = ''
    # Name is the board's display name.
    name: str = ''


setattr(Board, '__module__', 'dex_connectors.pinterest.models')


# GetPinInput identifies one Pin available to the authorized account.
@dataclass(frozen=True, slots=True)
class GetPinInput:
    # PinID is the numeric Pinterest Pin ID; blank is invalid.
    pin_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'pinId'})


setattr(GetPinInput, '__module__', 'dex_connectors.pinterest.models')


# Pin contains a stable Pinterest identity and its display title.
@dataclass(frozen=True, slots=True)
class Pin:
    # ID is the provider's stable numeric Pin ID.
    id: str = ''
    # BoardID is the numeric ID of the containing board.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})
    # Title is the Pin title, if supplied by Pinterest.
    title: str = ''


setattr(Pin, '__module__', 'dex_connectors.pinterest.models')


# ListBoardsInput selects one page of boards owned by the authorized account.
@dataclass(frozen=True, slots=True)
class ListBoardsInput:
    # PageSize limits the page to 1 through 250 boards; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Bookmark continues from a prior page; blank starts at the first page.
    bookmark: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBoardsInput, '__module__', 'dex_connectors.pinterest.models')


# BoardsPage holds one bounded page of boards and its continuation cursor.
@dataclass(frozen=True, slots=True)
class BoardsPage:
    # Boards are the identities on this page.
    boards: tuple[Board, ...] = ()
    # NextBookmark is blank after the last page.
    next_bookmark: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextBookmark'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'boards', _replace_nil_slices(self.boards, 1))


BoardsPage.__annotations__['boards'] = tuple[Board, ...] | None
BoardsPage.__dataclass_fields__['boards'].type = tuple[Board, ...] | None
setattr(BoardsPage, '__module__', 'dex_connectors.pinterest.models')


# ListBoardPinsInput selects a page of Pins on one board.
@dataclass(frozen=True, slots=True)
class ListBoardPinsInput:
    # BoardID is the numeric Pinterest board ID.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})
    # PageSize limits the page to 1 through 250 Pins; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Bookmark continues from a prior board Pin page; blank starts at the first page.
    bookmark: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBoardPinsInput, '__module__', 'dex_connectors.pinterest.models')


# PinsPage contains the selected Pins and the cursor for the next page.
@dataclass(frozen=True, slots=True)
class PinsPage:
    # Pins are the identities returned by this page request.
    pins: tuple[Pin, ...] = ()
    # NextBookmark is blank when no further page exists.
    next_bookmark: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextBookmark'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'pins', _replace_nil_slices(self.pins, 1))


PinsPage.__annotations__['pins'] = tuple[Pin, ...] | None
PinsPage.__dataclass_fields__['pins'].type = tuple[Pin, ...] | None
setattr(PinsPage, '__module__', 'dex_connectors.pinterest.models')


# ListBoardSectionsInput selects a page of sections on one board.
@dataclass(frozen=True, slots=True)
class ListBoardSectionsInput:
    # BoardID is the numeric Pinterest board ID.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})
    # PageSize limits the page to 1 through 250 sections; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Bookmark continues from a prior section page; blank starts at the first page.
    bookmark: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBoardSectionsInput, '__module__', 'dex_connectors.pinterest.models')


# BoardSection is one board section's identity and display name.
@dataclass(frozen=True, slots=True)
class BoardSection:
    # ID is the numeric Pinterest section ID.
    id: str = ''
    # Name is the section's display name.
    name: str = ''


setattr(BoardSection, '__module__', 'dex_connectors.pinterest.models')


# BoardSectionsPage holds one bounded page of sections and its cursor.
@dataclass(frozen=True, slots=True)
class BoardSectionsPage:
    # Sections are the identities on this page.
    sections: tuple[BoardSection, ...] = ()
    # NextBookmark is blank after the last page.
    next_bookmark: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextBookmark'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sections', _replace_nil_slices(self.sections, 1))


BoardSectionsPage.__annotations__['sections'] = tuple[BoardSection, ...] | None
BoardSectionsPage.__dataclass_fields__['sections'].type = tuple[BoardSection, ...] | None
setattr(BoardSectionsPage, '__module__', 'dex_connectors.pinterest.models')


# ListBoardSectionPinsInput selects a page of Pins on one board section.
@dataclass(frozen=True, slots=True)
class ListBoardSectionPinsInput:
    # BoardID is the numeric Pinterest board ID.
    board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'boardId'})
    # SectionID is the numeric Pinterest section ID.
    section_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sectionId'})
    # PageSize limits the page to 1 through 250 Pins; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Bookmark continues from a prior section Pin page; blank starts at the first page.
    bookmark: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBoardSectionPinsInput, '__module__', 'dex_connectors.pinterest.models')


# ListPinsInput selects one cursor-based page of owned Pins.
@dataclass(frozen=True, slots=True)
class ListPinsInput:
    # PageSize is the maximum count from 1 to 250; zero uses the provider default of 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Bookmark is the cursor returned by a previous PinsPage; blank starts at the first page.
    bookmark: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListPinsInput, '__module__', 'dex_connectors.pinterest.models')
