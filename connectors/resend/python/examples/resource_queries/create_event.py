# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create event in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateEventInput,
    EventReference,
    new_create_event_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-event group-label:"Resend"
# dex:explanation text:"Return the projected EventReference."
class _CompleteCreateEvent(dex.Step[MutationResult[EventReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateEvent"

    def execute(self, context: dex.Context, input: MutationResult[EventReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateEventFlow(dex.Flow[CreateEventInput]):
    """Create event in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateEvent()
        self._action = new_create_event_step(
            step_type="CreateEvent",
            step_input_type=CreateEventInput,
            annotations={
                "groupId": "create-event",
                "groupLabel": "Resend",
                "explanation": "Create event in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateEvent"

    def get_steps(self) -> dex.StepList[CreateEventInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
