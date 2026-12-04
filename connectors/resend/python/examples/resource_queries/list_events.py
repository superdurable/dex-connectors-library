# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List events from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, EventPage, ListEventsInput, new_list_events_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-events group-label:"Resend"
# dex:explanation text:"Return the projected EventPage."
class _CompleteListEvents(dex.Step[QueryResult[EventPage]]):
    def get_step_type(self) -> str:
        return "ReturnListEvents"

    def execute(self, context: dex.Context, input: QueryResult[EventPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListEventsFlow(dex.Flow[ListEventsInput]):
    """List events from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListEvents()
        self._read = new_list_events_step(
            step_type="ListEvents",
            step_input_type=ListEventsInput,
            annotations={
                "groupId": "list-events",
                "groupLabel": "Resend",
                "explanation": "List events from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListEvents"

    def get_steps(self) -> dex.StepList[ListEventsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
