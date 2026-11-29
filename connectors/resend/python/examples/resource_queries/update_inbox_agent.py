# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update inbox agent in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    InboxAgentReference,
    UpdateInboxAgentInput,
    new_update_inbox_agent_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-inbox-agent group-label:"Resend"
# dex:explanation text:"Return the projected InboxAgentReference."
class _CompleteUpdateInboxAgent(dex.Step[MutationResult[InboxAgentReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateInboxAgent"

    def execute(self, context: dex.Context, input: MutationResult[InboxAgentReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInboxAgentFlow(dex.Flow[UpdateInboxAgentInput]):
    """Update inbox agent in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateInboxAgent()
        self._action = new_update_inbox_agent_step(
            step_type="UpdateInboxAgent",
            step_input_type=UpdateInboxAgentInput,
            annotations={
                "groupId": "update-inbox-agent",
                "groupLabel": "Resend",
                "explanation": "Update inbox agent in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateInboxAgent"

    def get_steps(self) -> dex.StepList[UpdateInboxAgentInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
