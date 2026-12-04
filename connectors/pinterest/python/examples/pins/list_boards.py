# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pinterest page Flow using the listBoards Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.pinterest import (
    BoardsPage,
    Connection,
    ListBoardsInput,
    new_list_boards_step,
)

FLOW_TYPE = "PinterestListBoardsPython"
CONNECTION_NAME = "pinterest"
_CALL_STEP_TYPE = "CallListBoards"
_RESULT = dex.Attribute("pinterest-python-list-boards", BoardsPage)


@dataclass(frozen=True, slots=True)
class ListBoardsRequest:
    """Start input for the Pinterest ListBoards Flow."""

    page_size: int = field(default=0, metadata={"dex_json_name": "pageSize"})
    bookmark: str = field(default="", metadata={"dex_json_name": "bookmark"})


def map_to_operation_input(request: ListBoardsRequest) -> ListBoardsInput:
    """Map the Flow input to the connector Query."""
    return ListBoardsInput(page_size=request.page_size, bookmark=request.bookmark)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Start the Pinterest request."
class _StartRequest(dex.Step[ListBoardsRequest]):
    def get_step_type(self) -> str:
        return "StartListBoards"

    def execute(self, context: dex.Context, input: ListBoardsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListBoards"), input)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[BoardsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListBoards"

    def execute(self, context: dex.Context, input: QueryResult[BoardsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListBoardsFlow(dex.Flow[ListBoardsRequest]):
    """Run one listBoards read through the static pinterest connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the ListBoards Flow requires the static pinterest connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_boards_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListBoardsRequest,
            annotations={
                "groupId": "pinterest",
                "groupLabel": "Pinterest",
                "explanation": "Call the Pinterest ListBoards query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PinterestListBoardsPython"

    def get_steps(self) -> dex.StepList[ListBoardsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
