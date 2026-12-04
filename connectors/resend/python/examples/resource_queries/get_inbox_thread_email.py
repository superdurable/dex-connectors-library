# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get inbox thread email from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    GetInboxThreadEmailInput,
    InboxThreadEmail,
    new_get_inbox_thread_email_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-inbox-thread-email group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadEmail."
class _CompleteGetInboxThreadEmail(dex.Step[QueryResult[InboxThreadEmail]]):
    def get_step_type(self) -> str:
        return "ReturnGetInboxThreadEmail"

    def execute(self, context: dex.Context, input: QueryResult[InboxThreadEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInboxThreadEmailFlow(dex.Flow[GetInboxThreadEmailInput]):
    """Get inbox thread email from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetInboxThreadEmail()
        self._read = new_get_inbox_thread_email_step(
            step_type="GetInboxThreadEmail",
            step_input_type=GetInboxThreadEmailInput,
            annotations={
                "groupId": "get-inbox-thread-email",
                "groupLabel": "Resend",
                "explanation": "Get inbox thread email from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetInboxThreadEmail"

    def get_steps(self) -> dex.StepList[GetInboxThreadEmailInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
