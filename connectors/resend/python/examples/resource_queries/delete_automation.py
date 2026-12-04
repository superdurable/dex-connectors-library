# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete automation in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DeleteAutomationInput,
    DeletedAutomation,
    new_delete_automation_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:delete-automation group-label:"Resend"
# dex:explanation text:"Return the projected DeletedAutomation."
class _CompleteDeleteAutomation(dex.Step[MutationResult[DeletedAutomation]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteAutomation"

    def execute(self, context: dex.Context, input: MutationResult[DeletedAutomation]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAutomationFlow(dex.Flow[DeleteAutomationInput]):
    """Delete automation in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteAutomation()
        self._delete = new_delete_automation_step(
            step_type="DeleteAutomation",
            step_input_type=DeleteAutomationInput,
            annotations={
                "groupId": "delete-automation",
                "groupLabel": "Resend",
                "explanation": "Delete automation in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteAutomation"

    def get_steps(self) -> dex.StepList[DeleteAutomationInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
