# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get suppression from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetSuppressionInput, Suppression, new_get_suppression_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-suppression group-label:"Resend"
# dex:explanation text:"Return the projected Suppression."
class _CompleteGetSuppression(dex.Step[QueryResult[Suppression]]):
    def get_step_type(self) -> str:
        return "ReturnGetSuppression"

    def execute(self, context: dex.Context, input: QueryResult[Suppression]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSuppressionFlow(dex.Flow[GetSuppressionInput]):
    """Get suppression from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetSuppression()
        self._read = new_get_suppression_step(
            step_type="GetSuppression",
            step_input_type=GetSuppressionInput,
            annotations={
                "groupId": "get-suppression",
                "groupLabel": "Resend",
                "explanation": "Get suppression from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetSuppression"

    def get_steps(self) -> dex.StepList[GetSuppressionInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
