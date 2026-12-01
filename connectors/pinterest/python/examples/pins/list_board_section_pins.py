# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pinterest page Flow using the listBoardSectionPins Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.pinterest import (
    Connection,
    ListBoardSectionPinsInput,
    PinsPage,
    new_list_board_section_pins_step,
)

FLOW_TYPE = "PinterestListBoardSectionPinsPython"
CONNECTION_NAME = "pinterest"
_CALL_STEP_TYPE = "CallListBoardSectionPins"
_RESULT = dex.Attribute("pinterest-python-list-board-section-pins", PinsPage)


@dataclass(frozen=True, slots=True)
class ListBoardSectionPinsRequest:
    """Start input for the Pinterest ListBoardSectionPins Flow."""

    board_id: str = field(default="", metadata={"dex_json_name": "boardId"})
    section_id: str = field(default="", metadata={"dex_json_name": "sectionId"})
    page_size: int = field(default=0, metadata={"dex_json_name": "pageSize"})
    bookmark: str = field(default="", metadata={"dex_json_name": "bookmark"})


def map_to_operation_input(request: ListBoardSectionPinsRequest) -> ListBoardSectionPinsInput:
    """Map the Flow input to the connector Query."""
    return ListBoardSectionPinsInput(
        board_id=request.board_id,
        section_id=request.section_id,
        page_size=request.page_size,
        bookmark=request.bookmark,
    )


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Start the Pinterest request."
class _StartRequest(dex.Step[ListBoardSectionPinsRequest]):
    def get_step_type(self) -> str:
        return "StartListBoardSectionPins"

    def execute(self, context: dex.Context, input: ListBoardSectionPinsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListBoardSectionPins"), input)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[PinsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListBoardSectionPins"

    def execute(self, context: dex.Context, input: QueryResult[PinsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListBoardSectionPinsFlow(dex.Flow[ListBoardSectionPinsRequest]):
    """Run one listBoardSectionPins read through the static pinterest connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the ListBoardSectionPins Flow requires the static pinterest connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_board_section_pins_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListBoardSectionPinsRequest,
            annotations={
                "groupId": "pinterest",
                "groupLabel": "Pinterest",
                "explanation": "Call the Pinterest ListBoardSectionPins query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PinterestListBoardSectionPinsPython"

    def get_steps(self) -> dex.StepList[ListBoardSectionPinsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
