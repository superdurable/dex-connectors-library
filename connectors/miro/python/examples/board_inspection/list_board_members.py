# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one offset page of members on a board."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.miro import (
    BoardMembersPage,
    Connection,
    ListBoardMembersInput,
    new_list_board_members_step,
)

FLOW_TYPE = "MiroListBoardMembersPython"
CONNECTION_NAME = "miro"
_RESULT = dex.Attribute("miro-list-board-members", BoardMembersPage)


@dataclass(frozen=True)
class ListBoardMembersRequest:
    """Non-secret inputs for the listBoardMembers Flow."""

    boardId: str
    offset: int
    limit: int


def map_to_operation_input(request: ListBoardMembersRequest) -> ListBoardMembersInput:
    """Convert the Flow start input to the Miro query input."""
    return ListBoardMembersInput(board_id=request.boardId, offset=request.offset, limit=request.limit)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Start the Miro request."
class _StartRequest(dex.Step[ListBoardMembersRequest]):
    def get_step_type(self) -> str:
        return "StartListBoardMembers"

    def execute(self, context: dex.Context, input: ListBoardMembersRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListBoardMembers"), input)


# dex:group group-id:miro group-label:"Miro"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[BoardMembersPage]]):
    def get_step_type(self) -> str:
        return "CompleteListBoardMembers"

    def execute(self, context: dex.Context, input: QueryResult[BoardMembersPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListBoardMembersFlow(dex.Flow[ListBoardMembersRequest]):
    """Read one offset page of members on a board."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Miro connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("board inspection requires the static miro connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_board_members_step(
            step_type="CallListBoardMembers",
            step_input_type=ListBoardMembersRequest,
            annotations={
                "groupId": "miro",
                "groupLabel": "Miro",
                "explanation": "Read one offset page of members on a board.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MiroListBoardMembersPython"

    def get_steps(self) -> dex.StepList[ListBoardMembersRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
