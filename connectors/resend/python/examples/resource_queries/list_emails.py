# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List emails from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, EmailPage, ListEmailsInput, new_list_emails_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-emails group-label:"Resend"
# dex:explanation text:"Return the projected EmailPage."
class _CompleteListEmails(dex.Step[QueryResult[EmailPage]]):
    def get_step_type(self) -> str:
        return "ReturnListEmails"

    def execute(self, context: dex.Context, input: QueryResult[EmailPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListEmailsFlow(dex.Flow[ListEmailsInput]):
    """List emails from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListEmails()
        self._read = new_list_emails_step(
            step_type="ListEmails",
            step_input_type=ListEmailsInput,
            annotations={
                "groupId": "list-emails",
                "groupLabel": "Resend",
                "explanation": "List emails from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListEmails"

    def get_steps(self) -> dex.StepList[ListEmailsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
