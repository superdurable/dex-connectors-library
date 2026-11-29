# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List inbox drafts from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, InboxDraftPage, ListInboxDraftsInput, new_list_inbox_drafts_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-inbox-drafts group-label:"Resend"
# dex:explanation text:"Return the projected InboxDraftPage."
class _CompleteListInboxDrafts(dex.Step[QueryResult[InboxDraftPage]]):
    def get_step_type(self) -> str:
        return "ReturnListInboxDrafts"

    def execute(self, context: dex.Context, input: QueryResult[InboxDraftPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInboxDraftsFlow(dex.Flow[ListInboxDraftsInput]):
    """List inbox drafts from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListInboxDrafts()
        self._read = new_list_inbox_drafts_step(
            step_type="ListInboxDrafts",
            step_input_type=ListInboxDraftsInput,
            annotations={
                "groupId": "list-inbox-drafts",
                "groupLabel": "Resend",
                "explanation": "List inbox drafts from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListInboxDrafts"

    def get_steps(self) -> dex.StepList[ListInboxDraftsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
