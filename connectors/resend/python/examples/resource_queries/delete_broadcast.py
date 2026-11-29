# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete broadcast in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DeleteBroadcastInput,
    DeletedBroadcast,
    new_delete_broadcast_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:delete-broadcast group-label:"Resend"
# dex:explanation text:"Return the projected DeletedBroadcast."
class _CompleteDeleteBroadcast(dex.Step[MutationResult[DeletedBroadcast]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteBroadcast"

    def execute(self, context: dex.Context, input: MutationResult[DeletedBroadcast]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteBroadcastFlow(dex.Flow[DeleteBroadcastInput]):
    """Delete broadcast in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteBroadcast()
        self._delete = new_delete_broadcast_step(
            step_type="DeleteBroadcast",
            step_input_type=DeleteBroadcastInput,
            annotations={
                "groupId": "delete-broadcast",
                "groupLabel": "Resend",
                "explanation": "Delete broadcast in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteBroadcast"

    def get_steps(self) -> dex.StepList[DeleteBroadcastInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
