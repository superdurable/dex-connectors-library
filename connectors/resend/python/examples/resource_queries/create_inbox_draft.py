# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create inbox draft in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateInboxDraftInput,
    InboxDraftReference,
    new_create_inbox_draft_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-inbox-draft group-label:"Resend"
# dex:explanation text:"Return the projected InboxDraftReference."
class _CompleteCreateInboxDraft(dex.Step[MutationResult[InboxDraftReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateInboxDraft"

    def execute(self, context: dex.Context, input: MutationResult[InboxDraftReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateInboxDraftFlow(dex.Flow[CreateInboxDraftInput]):
    """Create inbox draft in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateInboxDraft()
        self._action = new_create_inbox_draft_step(
            step_type="CreateInboxDraft",
            step_input_type=CreateInboxDraftInput,
            annotations={
                "groupId": "create-inbox-draft",
                "groupLabel": "Resend",
                "explanation": "Create inbox draft in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateInboxDraft"

    def get_steps(self) -> dex.StepList[CreateInboxDraftInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
