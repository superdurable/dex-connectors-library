# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get inbox draft from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetInboxDraftInput, InboxDraft, new_get_inbox_draft_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-inbox-draft group-label:"Resend"
# dex:explanation text:"Return the projected InboxDraft."
class _CompleteGetInboxDraft(dex.Step[QueryResult[InboxDraft]]):
    def get_step_type(self) -> str:
        return "ReturnGetInboxDraft"

    def execute(self, context: dex.Context, input: QueryResult[InboxDraft]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInboxDraftFlow(dex.Flow[GetInboxDraftInput]):
    """Get inbox draft from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetInboxDraft()
        self._read = new_get_inbox_draft_step(
            step_type="GetInboxDraft",
            step_input_type=GetInboxDraftInput,
            annotations={
                "groupId": "get-inbox-draft",
                "groupLabel": "Resend",
                "explanation": "Get inbox draft from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetInboxDraft"

    def get_steps(self) -> dex.StepList[GetInboxDraftInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
