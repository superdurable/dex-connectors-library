# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update automation in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    AutomationReference,
    Connection,
    UpdateAutomationInput,
    new_update_automation_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-automation group-label:"Resend"
# dex:explanation text:"Return the projected AutomationReference."
class _CompleteUpdateAutomation(dex.Step[MutationResult[AutomationReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateAutomation"

    def execute(self, context: dex.Context, input: MutationResult[AutomationReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAutomationFlow(dex.Flow[UpdateAutomationInput]):
    """Update automation in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateAutomation()
        self._action = new_update_automation_step(
            step_type="UpdateAutomation",
            step_input_type=UpdateAutomationInput,
            annotations={
                "groupId": "update-automation",
                "groupLabel": "Resend",
                "explanation": "Update automation in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateAutomation"

    def get_steps(self) -> dex.StepList[UpdateAutomationInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
