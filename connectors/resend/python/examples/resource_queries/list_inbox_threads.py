# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List inbox threads from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    InboxThreadPage,
    ListInboxThreadsInput,
    new_list_inbox_threads_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-inbox-threads group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadPage."
class _CompleteListInboxThreads(dex.Step[QueryResult[InboxThreadPage]]):
    def get_step_type(self) -> str:
        return "ReturnListInboxThreads"

    def execute(self, context: dex.Context, input: QueryResult[InboxThreadPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInboxThreadsFlow(dex.Flow[ListInboxThreadsInput]):
    """List inbox threads from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListInboxThreads()
        self._read = new_list_inbox_threads_step(
            step_type="ListInboxThreads",
            step_input_type=ListInboxThreadsInput,
            annotations={
                "groupId": "list-inbox-threads",
                "groupLabel": "Resend",
                "explanation": "List inbox threads from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListInboxThreads"

    def get_steps(self) -> dex.StepList[ListInboxThreadsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
