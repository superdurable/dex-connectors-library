# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List inbox thread emails from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    InboxThreadEmailPage,
    ListInboxThreadEmailsInput,
    new_list_inbox_thread_emails_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-inbox-thread-emails group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadEmailPage."
class _CompleteListInboxThreadEmails(dex.Step[QueryResult[InboxThreadEmailPage]]):
    def get_step_type(self) -> str:
        return "ReturnListInboxThreadEmails"

    def execute(self, context: dex.Context, input: QueryResult[InboxThreadEmailPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInboxThreadEmailsFlow(dex.Flow[ListInboxThreadEmailsInput]):
    """List inbox thread emails from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListInboxThreadEmails()
        self._read = new_list_inbox_thread_emails_step(
            step_type="ListInboxThreadEmails",
            step_input_type=ListInboxThreadEmailsInput,
            annotations={
                "groupId": "list-inbox-thread-emails",
                "groupLabel": "Resend",
                "explanation": "List inbox thread emails from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListInboxThreadEmails"

    def get_steps(self) -> dex.StepList[ListInboxThreadEmailsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
