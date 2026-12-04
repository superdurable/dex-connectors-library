# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Duplicate automation in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    AutomationReference,
    Connection,
    DuplicateAutomationInput,
    new_duplicate_automation_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:duplicate-automation group-label:"Resend"
# dex:explanation text:"Return the projected AutomationReference."
class _CompleteDuplicateAutomation(dex.Step[MutationResult[AutomationReference]]):
    def get_step_type(self) -> str:
        return "ReturnDuplicateAutomation"

    def execute(self, context: dex.Context, input: MutationResult[AutomationReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DuplicateAutomationFlow(dex.Flow[DuplicateAutomationInput]):
    """Duplicate automation in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDuplicateAutomation()
        self._action = new_duplicate_automation_step(
            step_type="DuplicateAutomation",
            step_input_type=DuplicateAutomationInput,
            annotations={
                "groupId": "duplicate-automation",
                "groupLabel": "Resend",
                "explanation": "Duplicate automation in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            duplicated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDuplicateAutomation"

    def get_steps(self) -> dex.StepList[DuplicateAutomationInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
