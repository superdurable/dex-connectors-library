# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Search inbox threads from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    InboxThreadPage,
    SearchInboxThreadsInput,
    new_search_inbox_threads_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:search-inbox-threads group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadPage."
class _CompleteSearchInboxThreads(dex.Step[QueryResult[InboxThreadPage]]):
    def get_step_type(self) -> str:
        return "ReturnSearchInboxThreads"

    def execute(self, context: dex.Context, input: QueryResult[InboxThreadPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchInboxThreadsFlow(dex.Flow[SearchInboxThreadsInput]):
    """Search inbox threads from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteSearchInboxThreads()
        self._read = new_search_inbox_threads_step(
            step_type="SearchInboxThreads",
            step_input_type=SearchInboxThreadsInput,
            annotations={
                "groupId": "search-inbox-threads",
                "groupLabel": "Resend",
                "explanation": "Search inbox threads from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendSearchInboxThreads"

    def get_steps(self) -> dex.StepList[SearchInboxThreadsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
