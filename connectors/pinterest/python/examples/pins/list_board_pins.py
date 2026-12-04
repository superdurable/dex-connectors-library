# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pinterest page Flow using the listBoardPins Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.pinterest import (
    Connection,
    ListBoardPinsInput,
    PinsPage,
    new_list_board_pins_step,
)

FLOW_TYPE = "PinterestListBoardPinsPython"
CONNECTION_NAME = "pinterest"
_CALL_STEP_TYPE = "CallListBoardPins"
_RESULT = dex.Attribute("pinterest-python-list-board-pins", PinsPage)


@dataclass(frozen=True, slots=True)
class ListBoardPinsRequest:
    """Start input for the Pinterest ListBoardPins Flow."""

    board_id: str = field(default="", metadata={"dex_json_name": "boardId"})
    page_size: int = field(default=0, metadata={"dex_json_name": "pageSize"})
    bookmark: str = field(default="", metadata={"dex_json_name": "bookmark"})


def map_to_operation_input(request: ListBoardPinsRequest) -> ListBoardPinsInput:
    """Map the Flow input to the connector Query."""
    return ListBoardPinsInput(
        board_id=request.board_id, page_size=request.page_size, bookmark=request.bookmark
    )


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Start the Pinterest request."
class _StartRequest(dex.Step[ListBoardPinsRequest]):
    def get_step_type(self) -> str:
        return "StartListBoardPins"

    def execute(self, context: dex.Context, input: ListBoardPinsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListBoardPins"), input)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[PinsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListBoardPins"

    def execute(self, context: dex.Context, input: QueryResult[PinsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListBoardPinsFlow(dex.Flow[ListBoardPinsRequest]):
    """Run one listBoardPins read through the static pinterest connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the ListBoardPins Flow requires the static pinterest connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_board_pins_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListBoardPinsRequest,
            annotations={
                "groupId": "pinterest",
                "groupLabel": "Pinterest",
                "explanation": "Call the Pinterest ListBoardPins query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PinterestListBoardPinsPython"

    def get_steps(self) -> dex.StepList[ListBoardPinsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
