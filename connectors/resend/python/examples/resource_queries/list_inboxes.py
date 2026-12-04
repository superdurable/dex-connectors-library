# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List inboxes from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, InboxPage, ListInboxesInput, new_list_inboxes_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-inboxes group-label:"Resend"
# dex:explanation text:"Return the projected InboxPage."
class _CompleteListInboxes(dex.Step[QueryResult[InboxPage]]):
    def get_step_type(self) -> str:
        return "ReturnListInboxes"

    def execute(self, context: dex.Context, input: QueryResult[InboxPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInboxesFlow(dex.Flow[ListInboxesInput]):
    """List inboxes from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListInboxes()
        self._read = new_list_inboxes_step(
            step_type="ListInboxes",
            step_input_type=ListInboxesInput,
            annotations={
                "groupId": "list-inboxes",
                "groupLabel": "Resend",
                "explanation": "List inboxes from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListInboxes"

    def get_steps(self) -> dex.StepList[ListInboxesInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
