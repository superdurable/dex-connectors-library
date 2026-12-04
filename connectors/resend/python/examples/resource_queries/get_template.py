# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get template from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetTemplateInput, Template, new_get_template_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-template group-label:"Resend"
# dex:explanation text:"Return the projected Template."
class _CompleteGetTemplate(dex.Step[QueryResult[Template]]):
    def get_step_type(self) -> str:
        return "ReturnGetTemplate"

    def execute(self, context: dex.Context, input: QueryResult[Template]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTemplateFlow(dex.Flow[GetTemplateInput]):
    """Get template from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetTemplate()
        self._read = new_get_template_step(
            step_type="GetTemplate",
            step_input_type=GetTemplateInput,
            annotations={
                "groupId": "get-template",
                "groupLabel": "Resend",
                "explanation": "Get template from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetTemplate"

    def get_steps(self) -> dex.StepList[GetTemplateInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
