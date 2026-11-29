# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update broadcast in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    BroadcastReference,
    Connection,
    UpdateBroadcastInput,
    new_update_broadcast_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-broadcast group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastReference."
class _CompleteUpdateBroadcast(dex.Step[MutationResult[BroadcastReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateBroadcast"

    def execute(self, context: dex.Context, input: MutationResult[BroadcastReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateBroadcastFlow(dex.Flow[UpdateBroadcastInput]):
    """Update broadcast in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateBroadcast()
        self._action = new_update_broadcast_step(
            step_type="UpdateBroadcast",
            step_input_type=UpdateBroadcastInput,
            annotations={
                "groupId": "update-broadcast",
                "groupLabel": "Resend",
                "explanation": "Update broadcast in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateBroadcast"

    def get_steps(self) -> dex.StepList[UpdateBroadcastInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
