# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Stop automation in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import AutomationStatus, Connection, StopAutomationInput, new_stop_automation_step

CONNECTION_NAME = "resend"


# dex:group group-id:stop-automation group-label:"Resend"
# dex:explanation text:"Return the projected AutomationStatus."
class _CompleteStopAutomation(dex.Step[MutationResult[AutomationStatus]]):
    def get_step_type(self) -> str:
        return "ReturnStopAutomation"

    def execute(self, context: dex.Context, input: MutationResult[AutomationStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class StopAutomationFlow(dex.Flow[StopAutomationInput]):
    """Stop automation in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteStopAutomation()
        self._action = new_stop_automation_step(
            step_type="StopAutomation",
            step_input_type=StopAutomationInput,
            annotations={
                "groupId": "stop-automation",
                "groupLabel": "Resend",
                "explanation": "Stop automation in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            stopped=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendStopAutomation"

    def get_steps(self) -> dex.StepList[StopAutomationInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
