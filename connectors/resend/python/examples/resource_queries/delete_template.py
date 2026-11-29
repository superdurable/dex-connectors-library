# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete template in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeletedTemplate, DeleteTemplateInput, new_delete_template_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-template group-label:"Resend"
# dex:explanation text:"Return the projected DeletedTemplate."
class _CompleteDeleteTemplate(dex.Step[MutationResult[DeletedTemplate]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteTemplate"

    def execute(self, context: dex.Context, input: MutationResult[DeletedTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTemplateFlow(dex.Flow[DeleteTemplateInput]):
    """Delete template in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteTemplate()
        self._delete = new_delete_template_step(
            step_type="DeleteTemplate",
            step_input_type=DeleteTemplateInput,
            annotations={
                "groupId": "delete-template",
                "groupLabel": "Resend",
                "explanation": "Delete template in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteTemplate"

    def get_steps(self) -> dex.StepList[DeleteTemplateInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
