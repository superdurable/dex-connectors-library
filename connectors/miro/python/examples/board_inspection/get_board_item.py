# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read the identity and available text of one board item."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.miro import BoardItemMetadata, Connection, GetBoardItemInput, new_get_board_item_step

FLOW_TYPE = "MiroGetBoardItemPython"
CONNECTION_NAME = "miro"
_RESULT = dex.Attribute("miro-get-board-item", BoardItemMetadata)


@dataclass(frozen=True)
class GetBoardItemRequest:
    """Non-secret inputs for the getBoardItem Flow."""

    boardId: str
    itemId: str


def map_to_operation_input(request: GetBoardItemRequest) -> GetBoardItemInput:
    """Convert the Flow start input to the Miro query input."""
    return GetBoardItemInput(board_id=request.boardId, item_id=request.itemId)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Start the Miro request."
class _StartRequest(dex.Step[GetBoardItemRequest]):
    def get_step_type(self) -> str:
        return "StartGetBoardItem"

    def execute(self, context: dex.Context, input: GetBoardItemRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetBoardItem"), input)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[BoardItemMetadata]]):
    def get_step_type(self) -> str:
        return "CompleteGetBoardItem"

    def execute(self, context: dex.Context, input: QueryResult[BoardItemMetadata]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetBoardItemFlow(dex.Flow[GetBoardItemRequest]):
    """Read the identity and available text of one board item."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Miro connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("board inspection requires the static miro connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_board_item_step(
            step_type="CallGetBoardItem",
            step_input_type=GetBoardItemRequest,
            annotations={
                "groupId": "miro",
                "groupLabel": "Miro",
                "explanation": "Read the identity and available text of one board item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MiroGetBoardItemPython"

    def get_steps(self) -> dex.StepList[GetBoardItemRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
