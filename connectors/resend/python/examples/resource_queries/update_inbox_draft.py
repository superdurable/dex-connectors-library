# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update inbox draft in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    InboxDraftReference,
    UpdateInboxDraftInput,
    new_update_inbox_draft_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-inbox-draft group-label:"Resend"
# dex:explanation text:"Return the projected InboxDraftReference."
class _CompleteUpdateInboxDraft(dex.Step[MutationResult[InboxDraftReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateInboxDraft"

    def execute(self, context: dex.Context, input: MutationResult[InboxDraftReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInboxDraftFlow(dex.Flow[UpdateInboxDraftInput]):
    """Update inbox draft in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateInboxDraft()
        self._action = new_update_inbox_draft_step(
            step_type="UpdateInboxDraft",
            step_input_type=UpdateInboxDraftInput,
            annotations={
                "groupId": "update-inbox-draft",
                "groupLabel": "Resend",
                "explanation": "Update inbox draft in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateInboxDraft"

    def get_steps(self) -> dex.StepList[UpdateInboxDraftInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
