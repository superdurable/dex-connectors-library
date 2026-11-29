# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create broadcast in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    BroadcastReference,
    Connection,
    CreateBroadcastInput,
    new_create_broadcast_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-broadcast group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastReference."
class _CompleteCreateBroadcast(dex.Step[MutationResult[BroadcastReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateBroadcast"

    def execute(self, context: dex.Context, input: MutationResult[BroadcastReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateBroadcastFlow(dex.Flow[CreateBroadcastInput]):
    """Create broadcast in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateBroadcast()
        self._action = new_create_broadcast_step(
            step_type="CreateBroadcast",
            step_input_type=CreateBroadcastInput,
            annotations={
                "groupId": "create-broadcast",
                "groupLabel": "Resend",
                "explanation": "Create broadcast in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateBroadcast"

    def get_steps(self) -> dex.StepList[CreateBroadcastInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
