# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Send broadcast in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    BroadcastReference,
    Connection,
    SendBroadcastInput,
    new_send_broadcast_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:send-broadcast group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastReference."
class _CompleteSendBroadcast(dex.Step[MutationResult[BroadcastReference]]):
    def get_step_type(self) -> str:
        return "ReturnSendBroadcast"

    def execute(self, context: dex.Context, input: MutationResult[BroadcastReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendBroadcastFlow(dex.Flow[SendBroadcastInput]):
    """Send broadcast in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteSendBroadcast()
        self._action = new_send_broadcast_step(
            step_type="SendBroadcast",
            step_input_type=SendBroadcastInput,
            annotations={
                "groupId": "send-broadcast",
                "groupLabel": "Resend",
                "explanation": "Send broadcast in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendSendBroadcast"

    def get_steps(self) -> dex.StepList[SendBroadcastInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
