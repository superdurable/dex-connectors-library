# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create inbox in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateInboxInput,
    InboxReference,
    new_create_inbox_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-inbox group-label:"Resend"
# dex:explanation text:"Return the projected InboxReference."
class _CompleteCreateInbox(dex.Step[MutationResult[InboxReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateInbox"

    def execute(self, context: dex.Context, input: MutationResult[InboxReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateInboxFlow(dex.Flow[CreateInboxInput]):
    """Create inbox in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateInbox()
        self._action = new_create_inbox_step(
            step_type="CreateInbox",
            step_input_type=CreateInboxInput,
            annotations={
                "groupId": "create-inbox",
                "groupLabel": "Resend",
                "explanation": "Create inbox in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateInbox"

    def get_steps(self) -> dex.StepList[CreateInboxInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
