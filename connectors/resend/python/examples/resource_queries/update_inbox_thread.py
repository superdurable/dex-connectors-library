# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update inbox thread in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    InboxThreadReference,
    UpdateInboxThreadInput,
    new_update_inbox_thread_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-inbox-thread group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadReference."
class _CompleteUpdateInboxThread(dex.Step[MutationResult[InboxThreadReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateInboxThread"

    def execute(self, context: dex.Context, input: MutationResult[InboxThreadReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInboxThreadFlow(dex.Flow[UpdateInboxThreadInput]):
    """Update inbox thread in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateInboxThread()
        self._action = new_update_inbox_thread_step(
            step_type="UpdateInboxThread",
            step_input_type=UpdateInboxThreadInput,
            annotations={
                "groupId": "update-inbox-thread",
                "groupLabel": "Resend",
                "explanation": "Update inbox thread in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateInboxThread"

    def get_steps(self) -> dex.StepList[UpdateInboxThreadInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
