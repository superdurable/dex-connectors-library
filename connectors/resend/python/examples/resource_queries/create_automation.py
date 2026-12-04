# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create automation in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    AutomationReference,
    Connection,
    CreateAutomationInput,
    new_create_automation_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-automation group-label:"Resend"
# dex:explanation text:"Return the projected AutomationReference."
class _CompleteCreateAutomation(dex.Step[MutationResult[AutomationReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateAutomation"

    def execute(self, context: dex.Context, input: MutationResult[AutomationReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAutomationFlow(dex.Flow[CreateAutomationInput]):
    """Create automation in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateAutomation()
        self._action = new_create_automation_step(
            step_type="CreateAutomation",
            step_input_type=CreateAutomationInput,
            annotations={
                "groupId": "create-automation",
                "groupLabel": "Resend",
                "explanation": "Create automation in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateAutomation"

    def get_steps(self) -> dex.StepList[CreateAutomationInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
