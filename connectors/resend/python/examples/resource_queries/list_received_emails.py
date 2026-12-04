# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List received emails from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ListReceivedEmailsInput,
    ReceivedEmailPage,
    new_list_received_emails_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-received-emails group-label:"Resend"
# dex:explanation text:"Return the projected ReceivedEmailPage."
class _CompleteListReceivedEmails(dex.Step[QueryResult[ReceivedEmailPage]]):
    def get_step_type(self) -> str:
        return "ReturnListReceivedEmails"

    def execute(self, context: dex.Context, input: QueryResult[ReceivedEmailPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListReceivedEmailsFlow(dex.Flow[ListReceivedEmailsInput]):
    """List received emails from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListReceivedEmails()
        self._read = new_list_received_emails_step(
            step_type="ListReceivedEmails",
            step_input_type=ListReceivedEmailsInput,
            annotations={
                "groupId": "list-received-emails",
                "groupLabel": "Resend",
                "explanation": "List received emails from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListReceivedEmails"

    def get_steps(self) -> dex.StepList[ListReceivedEmailsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
