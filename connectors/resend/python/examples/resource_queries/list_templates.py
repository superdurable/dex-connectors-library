# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List templates from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, ListTemplatesInput, TemplatePage, new_list_templates_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-templates group-label:"Resend"
# dex:explanation text:"Return the projected TemplatePage."
class _CompleteListTemplates(dex.Step[QueryResult[TemplatePage]]):
    def get_step_type(self) -> str:
        return "ReturnListTemplates"

    def execute(self, context: dex.Context, input: QueryResult[TemplatePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTemplatesFlow(dex.Flow[ListTemplatesInput]):
    """List templates from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListTemplates()
        self._read = new_list_templates_step(
            step_type="ListTemplates",
            step_input_type=ListTemplatesInput,
            annotations={
                "groupId": "list-templates",
                "groupLabel": "Resend",
                "explanation": "List templates from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListTemplates"

    def get_steps(self) -> dex.StepList[ListTemplatesInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
