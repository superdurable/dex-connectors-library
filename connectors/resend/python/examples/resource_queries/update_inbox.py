# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update inbox in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    InboxReference,
    UpdateInboxInput,
    new_update_inbox_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-inbox group-label:"Resend"
# dex:explanation text:"Return the projected InboxReference."
class _CompleteUpdateInbox(dex.Step[MutationResult[InboxReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateInbox"

    def execute(self, context: dex.Context, input: MutationResult[InboxReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInboxFlow(dex.Flow[UpdateInboxInput]):
    """Update inbox in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateInbox()
        self._action = new_update_inbox_step(
            step_type="UpdateInbox",
            step_input_type=UpdateInboxInput,
            annotations={
                "groupId": "update-inbox",
                "groupLabel": "Resend",
                "explanation": "Update inbox in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateInbox"

    def get_steps(self) -> dex.StepList[UpdateInboxInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
