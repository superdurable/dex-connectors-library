# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Cancel broadcast in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    BroadcastReference,
    CancelBroadcastInput,
    Connection,
    new_cancel_broadcast_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:cancel-broadcast group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastReference."
class _CompleteCancelBroadcast(dex.Step[MutationResult[BroadcastReference]]):
    def get_step_type(self) -> str:
        return "ReturnCancelBroadcast"

    def execute(self, context: dex.Context, input: MutationResult[BroadcastReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelBroadcastFlow(dex.Flow[CancelBroadcastInput]):
    """Cancel broadcast in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCancelBroadcast()
        self._action = new_cancel_broadcast_step(
            step_type="CancelBroadcast",
            step_input_type=CancelBroadcastInput,
            annotations={
                "groupId": "cancel-broadcast",
                "groupLabel": "Resend",
                "explanation": "Cancel broadcast in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            cancelled=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCancelBroadcast"

    def get_steps(self) -> dex.StepList[CancelBroadcastInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
