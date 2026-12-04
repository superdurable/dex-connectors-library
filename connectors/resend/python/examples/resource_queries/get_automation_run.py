# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get automation run from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    AutomationRun,
    Connection,
    GetAutomationRunInput,
    new_get_automation_run_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-automation-run group-label:"Resend"
# dex:explanation text:"Return the projected AutomationRun."
class _CompleteGetAutomationRun(dex.Step[QueryResult[AutomationRun]]):
    def get_step_type(self) -> str:
        return "ReturnGetAutomationRun"

    def execute(self, context: dex.Context, input: QueryResult[AutomationRun]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAutomationRunFlow(dex.Flow[GetAutomationRunInput]):
    """Get automation run from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetAutomationRun()
        self._read = new_get_automation_run_step(
            step_type="GetAutomationRun",
            step_input_type=GetAutomationRunInput,
            annotations={
                "groupId": "get-automation-run",
                "groupLabel": "Resend",
                "explanation": "Get automation run from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetAutomationRun"

    def get_steps(self) -> dex.StepList[GetAutomationRunInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
