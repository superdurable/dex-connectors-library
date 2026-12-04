# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete event in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeletedEvent, DeleteEventInput, new_delete_event_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-event group-label:"Resend"
# dex:explanation text:"Return the projected DeletedEvent."
class _CompleteDeleteEvent(dex.Step[MutationResult[DeletedEvent]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteEvent"

    def execute(self, context: dex.Context, input: MutationResult[DeletedEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteEventFlow(dex.Flow[DeleteEventInput]):
    """Delete event in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteEvent()
        self._delete = new_delete_event_step(
            step_type="DeleteEvent",
            step_input_type=DeleteEventInput,
            annotations={
                "groupId": "delete-event",
                "groupLabel": "Resend",
                "explanation": "Delete event in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteEvent"

    def get_steps(self) -> dex.StepList[DeleteEventInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
