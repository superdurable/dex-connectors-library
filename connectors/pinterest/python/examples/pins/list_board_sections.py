# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pinterest page Flow using the listBoardSections Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.pinterest import (
    BoardSectionsPage,
    Connection,
    ListBoardSectionsInput,
    new_list_board_sections_step,
)

FLOW_TYPE = "PinterestListBoardSectionsPython"
CONNECTION_NAME = "pinterest"
_CALL_STEP_TYPE = "CallListBoardSections"
_RESULT = dex.Attribute("pinterest-python-list-board-sections", BoardSectionsPage)


@dataclass(frozen=True, slots=True)
class ListBoardSectionsRequest:
    """Start input for the Pinterest ListBoardSections Flow."""

    board_id: str = field(default="", metadata={"dex_json_name": "boardId"})
    page_size: int = field(default=0, metadata={"dex_json_name": "pageSize"})
    bookmark: str = field(default="", metadata={"dex_json_name": "bookmark"})


def map_to_operation_input(request: ListBoardSectionsRequest) -> ListBoardSectionsInput:
    """Map the Flow input to the connector Query."""
    return ListBoardSectionsInput(
        board_id=request.board_id, page_size=request.page_size, bookmark=request.bookmark
    )


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Start the Pinterest request."
class _StartRequest(dex.Step[ListBoardSectionsRequest]):
    def get_step_type(self) -> str:
        return "StartListBoardSections"

    def execute(self, context: dex.Context, input: ListBoardSectionsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListBoardSections"), input)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[BoardSectionsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListBoardSections"

    def execute(self, context: dex.Context, input: QueryResult[BoardSectionsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListBoardSectionsFlow(dex.Flow[ListBoardSectionsRequest]):
    """Run one listBoardSections read through the static pinterest connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the ListBoardSections Flow requires the static pinterest connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_board_sections_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListBoardSectionsRequest,
            annotations={
                "groupId": "pinterest",
                "groupLabel": "Pinterest",
                "explanation": "Call the Pinterest ListBoardSections query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PinterestListBoardSectionsPython"

    def get_steps(self) -> dex.StepList[ListBoardSectionsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
