# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one offset page of accessible boards."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.miro import BoardsPage, Connection, ListBoardsInput, new_list_boards_step

FLOW_TYPE = "MiroListBoardsPython"
CONNECTION_NAME = "miro"
_RESULT = dex.Attribute("miro-list-boards", BoardsPage)


@dataclass(frozen=True)
class ListBoardsRequest:
    """Non-secret inputs for the listBoards Flow."""

    offset: int
    limit: int
    query: str = ""


def map_to_operation_input(request: ListBoardsRequest) -> ListBoardsInput:
    """Convert the Flow start input to the Miro query input."""
    return ListBoardsInput(offset=request.offset, limit=request.limit, query=request.query)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Start the Miro request."
class _StartRequest(dex.Step[ListBoardsRequest]):
    def get_step_type(self) -> str:
        return "StartListBoards"

    def execute(self, context: dex.Context, input: ListBoardsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListBoards"), input)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[BoardsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListBoards"

    def execute(self, context: dex.Context, input: QueryResult[BoardsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListBoardsFlow(dex.Flow[ListBoardsRequest]):
    """Read one offset page of accessible boards."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Miro connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("board inspection requires the static miro connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_boards_step(
            step_type="CallListBoards",
            step_input_type=ListBoardsRequest,
            annotations={
                "groupId": "miro",
                "groupLabel": "Miro",
                "explanation": "Read one offset page of accessible boards.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MiroListBoardsPython"

    def get_steps(self) -> dex.StepList[ListBoardsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
