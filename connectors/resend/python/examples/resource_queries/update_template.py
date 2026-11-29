# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update template in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    TemplateReference,
    UpdateTemplateInput,
    new_update_template_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-template group-label:"Resend"
# dex:explanation text:"Return the projected TemplateReference."
class _CompleteUpdateTemplate(dex.Step[MutationResult[TemplateReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateTemplate"

    def execute(self, context: dex.Context, input: MutationResult[TemplateReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTemplateFlow(dex.Flow[UpdateTemplateInput]):
    """Update template in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateTemplate()
        self._action = new_update_template_step(
            step_type="UpdateTemplate",
            step_input_type=UpdateTemplateInput,
            annotations={
                "groupId": "update-template",
                "groupLabel": "Resend",
                "explanation": "Update template in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateTemplate"

    def get_steps(self) -> dex.StepList[UpdateTemplateInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
