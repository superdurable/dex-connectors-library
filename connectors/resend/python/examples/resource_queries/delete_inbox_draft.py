# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete inbox draft in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DeletedInboxDraft,
    DeleteInboxDraftInput,
    new_delete_inbox_draft_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:delete-inbox-draft group-label:"Resend"
# dex:explanation text:"Return the projected DeletedInboxDraft."
class _CompleteDeleteInboxDraft(dex.Step[MutationResult[DeletedInboxDraft]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteInboxDraft"

    def execute(self, context: dex.Context, input: MutationResult[DeletedInboxDraft]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteInboxDraftFlow(dex.Flow[DeleteInboxDraftInput]):
    """Delete inbox draft in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteInboxDraft()
        self._delete = new_delete_inbox_draft_step(
            step_type="DeleteInboxDraft",
            step_input_type=DeleteInboxDraftInput,
            annotations={
                "groupId": "delete-inbox-draft",
                "groupLabel": "Resend",
                "explanation": "Delete inbox draft in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteInboxDraft"

    def get_steps(self) -> dex.StepList[DeleteInboxDraftInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
