# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get event from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, Event, GetEventInput, new_get_event_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-event group-label:"Resend"
# dex:explanation text:"Return the projected Event."
class _CompleteGetEvent(dex.Step[QueryResult[Event]]):
    def get_step_type(self) -> str:
        return "ReturnGetEvent"

    def execute(self, context: dex.Context, input: QueryResult[Event]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetEventFlow(dex.Flow[GetEventInput]):
    """Get event from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetEvent()
        self._read = new_get_event_step(
            step_type="GetEvent",
            step_input_type=GetEventInput,
            annotations={
                "groupId": "get-event",
                "groupLabel": "Resend",
                "explanation": "Get event from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetEvent"

    def get_steps(self) -> dex.StepList[GetEventInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
