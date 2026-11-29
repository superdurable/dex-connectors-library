# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete suppression in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DeletedSuppression,
    DeleteSuppressionInput,
    new_delete_suppression_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:delete-suppression group-label:"Resend"
# dex:explanation text:"Return the projected DeletedSuppression."
class _CompleteDeleteSuppression(dex.Step[MutationResult[DeletedSuppression]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteSuppression"

    def execute(self, context: dex.Context, input: MutationResult[DeletedSuppression]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSuppressionFlow(dex.Flow[DeleteSuppressionInput]):
    """Delete suppression in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteSuppression()
        self._delete = new_delete_suppression_step(
            step_type="DeleteSuppression",
            step_input_type=DeleteSuppressionInput,
            annotations={
                "groupId": "delete-suppression",
                "groupLabel": "Resend",
                "explanation": "Delete suppression in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteSuppression"

    def get_steps(self) -> dex.StepList[DeleteSuppressionInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
