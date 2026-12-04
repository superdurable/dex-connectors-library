# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one cursor page of items on a board."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.miro import BoardItemsPage, Connection, ListBoardItemsInput, new_list_board_items_step

FLOW_TYPE = "MiroListBoardItemsPython"
CONNECTION_NAME = "miro"
_RESULT = dex.Attribute("miro-list-board-items", BoardItemsPage)


@dataclass(frozen=True)
class ListBoardItemsRequest:
    """Non-secret inputs for the listBoardItems Flow."""

    boardId: str
    limit: int
    cursor: str = ""


def map_to_operation_input(request: ListBoardItemsRequest) -> ListBoardItemsInput:
    """Convert the Flow start input to the Miro query input."""
    return ListBoardItemsInput(board_id=request.boardId, limit=request.limit, cursor=request.cursor)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Start the Miro request."
class _StartRequest(dex.Step[ListBoardItemsRequest]):
    def get_step_type(self) -> str:
        return "StartListBoardItems"

    def execute(self, context: dex.Context, input: ListBoardItemsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListBoardItems"), input)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[BoardItemsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListBoardItems"

    def execute(self, context: dex.Context, input: QueryResult[BoardItemsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListBoardItemsFlow(dex.Flow[ListBoardItemsRequest]):
    """Read one cursor page of items on a board."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Miro connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("board inspection requires the static miro connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_board_items_step(
            step_type="CallListBoardItems",
            step_input_type=ListBoardItemsRequest,
            annotations={
                "groupId": "miro",
                "groupLabel": "Miro",
                "explanation": "Read one cursor page of items on a board.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MiroListBoardItemsPython"

    def get_steps(self) -> dex.StepList[ListBoardItemsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
