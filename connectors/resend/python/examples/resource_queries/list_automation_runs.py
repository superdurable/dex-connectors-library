# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List automation runs from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    AutomationRunPage,
    Connection,
    ListAutomationRunsInput,
    new_list_automation_runs_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-automation-runs group-label:"Resend"
# dex:explanation text:"Return the projected AutomationRunPage."
class _CompleteListAutomationRuns(dex.Step[QueryResult[AutomationRunPage]]):
    def get_step_type(self) -> str:
        return "ReturnListAutomationRuns"

    def execute(self, context: dex.Context, input: QueryResult[AutomationRunPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAutomationRunsFlow(dex.Flow[ListAutomationRunsInput]):
    """List automation runs from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListAutomationRuns()
        self._read = new_list_automation_runs_step(
            step_type="ListAutomationRuns",
            step_input_type=ListAutomationRunsInput,
            annotations={
                "groupId": "list-automation-runs",
                "groupLabel": "Resend",
                "explanation": "List automation runs from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListAutomationRuns"

    def get_steps(self) -> dex.StepList[ListAutomationRunsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
