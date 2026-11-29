# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get usage from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import AccountUsage, Connection, GetUsageInput, new_get_usage_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-usage group-label:"Resend"
# dex:explanation text:"Return the projected AccountUsage."
class _CompleteGetUsage(dex.Step[QueryResult[AccountUsage]]):
    def get_step_type(self) -> str:
        return "ReturnGetUsage"

    def execute(self, context: dex.Context, input: QueryResult[AccountUsage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUsageFlow(dex.Flow[GetUsageInput]):
    """Get usage from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetUsage()
        self._read = new_get_usage_step(
            step_type="GetUsage",
            step_input_type=GetUsageInput,
            annotations={
                "groupId": "get-usage",
                "groupLabel": "Resend",
                "explanation": "Get usage from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetUsage"

    def get_steps(self) -> dex.StepList[GetUsageInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
