# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List broadcasts from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import BroadcastPage, Connection, ListBroadcastsInput, new_list_broadcasts_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-broadcasts group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastPage."
class _CompleteListBroadcasts(dex.Step[QueryResult[BroadcastPage]]):
    def get_step_type(self) -> str:
        return "ReturnListBroadcasts"

    def execute(self, context: dex.Context, input: QueryResult[BroadcastPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBroadcastsFlow(dex.Flow[ListBroadcastsInput]):
    """List broadcasts from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListBroadcasts()
        self._read = new_list_broadcasts_step(
            step_type="ListBroadcasts",
            step_input_type=ListBroadcastsInput,
            annotations={
                "groupId": "list-broadcasts",
                "groupLabel": "Resend",
                "explanation": "List broadcasts from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListBroadcasts"

    def get_steps(self) -> dex.StepList[ListBroadcastsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
