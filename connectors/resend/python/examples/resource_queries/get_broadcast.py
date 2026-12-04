# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get broadcast from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Broadcast, Connection, GetBroadcastInput, new_get_broadcast_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-broadcast group-label:"Resend"
# dex:explanation text:"Return the projected Broadcast."
class _CompleteGetBroadcast(dex.Step[QueryResult[Broadcast]]):
    def get_step_type(self) -> str:
        return "ReturnGetBroadcast"

    def execute(self, context: dex.Context, input: QueryResult[Broadcast]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetBroadcastFlow(dex.Flow[GetBroadcastInput]):
    """Get broadcast from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetBroadcast()
        self._read = new_get_broadcast_step(
            step_type="GetBroadcast",
            step_input_type=GetBroadcastInput,
            annotations={
                "groupId": "get-broadcast",
                "groupLabel": "Resend",
                "explanation": "Get broadcast from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetBroadcast"

    def get_steps(self) -> dex.StepList[GetBroadcastInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
