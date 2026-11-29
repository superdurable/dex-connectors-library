# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Send event in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    EventSendReference,
    SendEventInput,
    new_send_event_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:send-event group-label:"Resend"
# dex:explanation text:"Return the projected EventSendReference."
class _CompleteSendEvent(dex.Step[MutationResult[EventSendReference]]):
    def get_step_type(self) -> str:
        return "ReturnSendEvent"

    def execute(self, context: dex.Context, input: MutationResult[EventSendReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendEventFlow(dex.Flow[SendEventInput]):
    """Send event in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteSendEvent()
        self._action = new_send_event_step(
            step_type="SendEvent",
            step_input_type=SendEventInput,
            annotations={
                "groupId": "send-event",
                "groupLabel": "Resend",
                "explanation": "Send event in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendSendEvent"

    def get_steps(self) -> dex.StepList[SendEventInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
