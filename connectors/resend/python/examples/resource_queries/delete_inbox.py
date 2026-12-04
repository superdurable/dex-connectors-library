# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete inbox in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeletedInbox, DeleteInboxInput, new_delete_inbox_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-inbox group-label:"Resend"
# dex:explanation text:"Return the projected DeletedInbox."
class _CompleteDeleteInbox(dex.Step[MutationResult[DeletedInbox]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteInbox"

    def execute(self, context: dex.Context, input: MutationResult[DeletedInbox]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteInboxFlow(dex.Flow[DeleteInboxInput]):
    """Delete inbox in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteInbox()
        self._delete = new_delete_inbox_step(
            step_type="DeleteInbox",
            step_input_type=DeleteInboxInput,
            annotations={
                "groupId": "delete-inbox",
                "groupLabel": "Resend",
                "explanation": "Delete inbox in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteInbox"

    def get_steps(self) -> dex.StepList[DeleteInboxInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
