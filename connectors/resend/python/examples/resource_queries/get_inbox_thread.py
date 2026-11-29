# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get inbox thread from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    GetInboxThreadInput,
    InboxThreadReference,
    new_get_inbox_thread_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-inbox-thread group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadReference."
class _CompleteGetInboxThread(dex.Step[QueryResult[InboxThreadReference]]):
    def get_step_type(self) -> str:
        return "ReturnGetInboxThread"

    def execute(self, context: dex.Context, input: QueryResult[InboxThreadReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInboxThreadFlow(dex.Flow[GetInboxThreadInput]):
    """Get inbox thread from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetInboxThread()
        self._read = new_get_inbox_thread_step(
            step_type="GetInboxThread",
            step_input_type=GetInboxThreadInput,
            annotations={
                "groupId": "get-inbox-thread",
                "groupLabel": "Resend",
                "explanation": "Get inbox thread from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetInboxThread"

    def get_steps(self) -> dex.StepList[GetInboxThreadInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
