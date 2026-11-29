# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update event in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    EventReference,
    UpdateEventInput,
    new_update_event_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-event group-label:"Resend"
# dex:explanation text:"Return the projected EventReference."
class _CompleteUpdateEvent(dex.Step[MutationResult[EventReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateEvent"

    def execute(self, context: dex.Context, input: MutationResult[EventReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateEventFlow(dex.Flow[UpdateEventInput]):
    """Update event in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateEvent()
        self._action = new_update_event_step(
            step_type="UpdateEvent",
            step_input_type=UpdateEventInput,
            annotations={
                "groupId": "update-event",
                "groupLabel": "Resend",
                "explanation": "Update event in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateEvent"

    def get_steps(self) -> dex.StepList[UpdateEventInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
