# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pinterest page Flow using the getBoard Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.pinterest import (
    Board,
    Connection,
    GetBoardInput,
    new_get_board_step,
)

FLOW_TYPE = "PinterestGetBoardPython"
CONNECTION_NAME = "pinterest"
_CALL_STEP_TYPE = "CallGetBoard"
_RESULT = dex.Attribute("pinterest-python-get-board", Board)


@dataclass(frozen=True, slots=True)
class GetBoardRequest:
    """Start input for the Pinterest GetBoard Flow."""

    board_id: str = field(default="", metadata={"dex_json_name": "boardId"})


def map_to_operation_input(request: GetBoardRequest) -> GetBoardInput:
    """Map the Flow input to the connector Query."""
    return GetBoardInput(board_id=request.board_id)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Start the Pinterest request."
class _StartRequest(dex.Step[GetBoardRequest]):
    def get_step_type(self) -> str:
        return "StartGetBoard"

    def execute(self, context: dex.Context, input: GetBoardRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetBoard"), input)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[Board]]):
    def get_step_type(self) -> str:
        return "CompleteGetBoard"

    def execute(self, context: dex.Context, input: QueryResult[Board]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetBoardFlow(dex.Flow[GetBoardRequest]):
    """Run one getBoard read through the static pinterest connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the GetBoard Flow requires the static pinterest connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_board_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=GetBoardRequest,
            annotations={
                "groupId": "pinterest",
                "groupLabel": "Pinterest",
                "explanation": "Call the Pinterest GetBoard query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PinterestGetBoardPython"

    def get_steps(self) -> dex.StepList[GetBoardRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
