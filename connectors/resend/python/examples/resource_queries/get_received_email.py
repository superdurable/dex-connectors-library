# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get received email from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    GetReceivedEmailInput,
    ReceivedEmail,
    new_get_received_email_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-received-email group-label:"Resend"
# dex:explanation text:"Return the projected ReceivedEmail."
class _CompleteGetReceivedEmail(dex.Step[QueryResult[ReceivedEmail]]):
    def get_step_type(self) -> str:
        return "ReturnGetReceivedEmail"

    def execute(self, context: dex.Context, input: QueryResult[ReceivedEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetReceivedEmailFlow(dex.Flow[GetReceivedEmailInput]):
    """Get received email from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetReceivedEmail()
        self._read = new_get_received_email_step(
            step_type="GetReceivedEmail",
            step_input_type=GetReceivedEmailInput,
            annotations={
                "groupId": "get-received-email",
                "groupLabel": "Resend",
                "explanation": "Get received email from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetReceivedEmail"

    def get_steps(self) -> dex.StepList[GetReceivedEmailInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
