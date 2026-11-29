# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete inbox thread in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DeletedInboxThread,
    DeleteInboxThreadInput,
    new_delete_inbox_thread_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:delete-inbox-thread group-label:"Resend"
# dex:explanation text:"Return the projected DeletedInboxThread."
class _CompleteDeleteInboxThread(dex.Step[MutationResult[DeletedInboxThread]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteInboxThread"

    def execute(self, context: dex.Context, input: MutationResult[DeletedInboxThread]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteInboxThreadFlow(dex.Flow[DeleteInboxThreadInput]):
    """Delete inbox thread in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteInboxThread()
        self._delete = new_delete_inbox_thread_step(
            step_type="DeleteInboxThread",
            step_input_type=DeleteInboxThreadInput,
            annotations={
                "groupId": "delete-inbox-thread",
                "groupLabel": "Resend",
                "explanation": "Delete inbox thread in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteInboxThread"

    def get_steps(self) -> dex.StepList[DeleteInboxThreadInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
