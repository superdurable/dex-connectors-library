# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get automation from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Automation, Connection, GetAutomationInput, new_get_automation_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-automation group-label:"Resend"
# dex:explanation text:"Return the projected Automation."
class _CompleteGetAutomation(dex.Step[QueryResult[Automation]]):
    def get_step_type(self) -> str:
        return "ReturnGetAutomation"

    def execute(self, context: dex.Context, input: QueryResult[Automation]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAutomationFlow(dex.Flow[GetAutomationInput]):
    """Get automation from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetAutomation()
        self._read = new_get_automation_step(
            step_type="GetAutomation",
            step_input_type=GetAutomationInput,
            annotations={
                "groupId": "get-automation",
                "groupLabel": "Resend",
                "explanation": "Get automation from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetAutomation"

    def get_steps(self) -> dex.StepList[GetAutomationInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
