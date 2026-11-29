# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get inbox agent from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetInboxAgentInput, InboxAgentSettings, new_get_inbox_agent_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-inbox-agent group-label:"Resend"
# dex:explanation text:"Return the projected InboxAgentSettings."
class _CompleteGetInboxAgent(dex.Step[QueryResult[InboxAgentSettings]]):
    def get_step_type(self) -> str:
        return "ReturnGetInboxAgent"

    def execute(self, context: dex.Context, input: QueryResult[InboxAgentSettings]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInboxAgentFlow(dex.Flow[GetInboxAgentInput]):
    """Get inbox agent from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetInboxAgent()
        self._read = new_get_inbox_agent_step(
            step_type="GetInboxAgent",
            step_input_type=GetInboxAgentInput,
            annotations={
                "groupId": "get-inbox-agent",
                "groupLabel": "Resend",
                "explanation": "Get inbox agent from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetInboxAgent"

    def get_steps(self) -> dex.StepList[GetInboxAgentInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
