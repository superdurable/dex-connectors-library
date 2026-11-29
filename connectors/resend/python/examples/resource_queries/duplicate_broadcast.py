# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Duplicate broadcast in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    BroadcastReference,
    Connection,
    DuplicateBroadcastInput,
    new_duplicate_broadcast_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:duplicate-broadcast group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastReference."
class _CompleteDuplicateBroadcast(dex.Step[MutationResult[BroadcastReference]]):
    def get_step_type(self) -> str:
        return "ReturnDuplicateBroadcast"

    def execute(self, context: dex.Context, input: MutationResult[BroadcastReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DuplicateBroadcastFlow(dex.Flow[DuplicateBroadcastInput]):
    """Duplicate broadcast in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDuplicateBroadcast()
        self._action = new_duplicate_broadcast_step(
            step_type="DuplicateBroadcast",
            step_input_type=DuplicateBroadcastInput,
            annotations={
                "groupId": "duplicate-broadcast",
                "groupLabel": "Resend",
                "explanation": "Duplicate broadcast in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            duplicated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDuplicateBroadcast"

    def get_steps(self) -> dex.StepList[DuplicateBroadcastInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
