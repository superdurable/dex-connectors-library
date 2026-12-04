# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create suppression in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateSuppressionInput,
    SuppressionReference,
    new_create_suppression_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-suppression group-label:"Resend"
# dex:explanation text:"Return the projected SuppressionReference."
class _CompleteCreateSuppression(dex.Step[MutationResult[SuppressionReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateSuppression"

    def execute(self, context: dex.Context, input: MutationResult[SuppressionReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSuppressionFlow(dex.Flow[CreateSuppressionInput]):
    """Create suppression in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateSuppression()
        self._action = new_create_suppression_step(
            step_type="CreateSuppression",
            step_input_type=CreateSuppressionInput,
            annotations={
                "groupId": "create-suppression",
                "groupLabel": "Resend",
                "explanation": "Create suppression in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateSuppression"

    def get_steps(self) -> dex.StepList[CreateSuppressionInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
