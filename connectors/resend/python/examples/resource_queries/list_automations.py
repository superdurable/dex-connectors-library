# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List automations from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import AutomationPage, Connection, ListAutomationsInput, new_list_automations_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-automations group-label:"Resend"
# dex:explanation text:"Return the projected AutomationPage."
class _CompleteListAutomations(dex.Step[QueryResult[AutomationPage]]):
    def get_step_type(self) -> str:
        return "ReturnListAutomations"

    def execute(self, context: dex.Context, input: QueryResult[AutomationPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAutomationsFlow(dex.Flow[ListAutomationsInput]):
    """List automations from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListAutomations()
        self._read = new_list_automations_step(
            step_type="ListAutomations",
            step_input_type=ListAutomationsInput,
            annotations={
                "groupId": "list-automations",
                "groupLabel": "Resend",
                "explanation": "List automations from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListAutomations"

    def get_steps(self) -> dex.StepList[ListAutomationsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
