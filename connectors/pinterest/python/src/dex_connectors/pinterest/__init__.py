# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Pinterest operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    Board,
    BoardSection,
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
from .operations import (
    GetBoardOperation,
    GetPinOperation,
    ListBoardPinsOperation,
    ListBoardSectionPinsOperation,
    ListBoardSectionsOperation,
    ListBoardsOperation,
    ListPinsOperation,
)
from .steps import (
    new_get_board_step,
    new_get_pin_step,
    new_list_board_pins_step,
    new_list_board_section_pins_step,
    new_list_board_sections_step,
    new_list_boards_step,
    new_list_pins_step,
)

__all__ = [
    "Board",
    "BoardSection",
    "BoardSectionsPage",
    "BoardsPage",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetBoardInput",
    "GetBoardOperation",
    "GetPinInput",
    "GetPinOperation",
    "ListBoardPinsInput",
    "ListBoardPinsOperation",
    "ListBoardSectionPinsInput",
    "ListBoardSectionPinsOperation",
    "ListBoardSectionsInput",
    "ListBoardSectionsOperation",
    "ListBoardsInput",
    "ListBoardsOperation",
    "ListPinsInput",
    "ListPinsOperation",
    "Pin",
    "PinsPage",
    "new_connection",
    "new_connection_with_operations",
    "new_get_board_step",
    "new_get_pin_step",
    "new_list_board_pins_step",
    "new_list_board_section_pins_step",
    "new_list_board_sections_step",
    "new_list_boards_step",
    "new_list_pins_step",
    "new_project_connection",
]
