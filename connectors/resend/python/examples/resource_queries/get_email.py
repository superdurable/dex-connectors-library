# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get email from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, Email, GetEmailInput, new_get_email_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-email group-label:"Resend"
# dex:explanation text:"Return the projected Email."
class _CompleteGetEmail(dex.Step[QueryResult[Email]]):
    def get_step_type(self) -> str:
        return "ReturnGetEmail"

    def execute(self, context: dex.Context, input: QueryResult[Email]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetEmailFlow(dex.Flow[GetEmailInput]):
    """Get email from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetEmail()
        self._read = new_get_email_step(
            step_type="GetEmail",
            step_input_type=GetEmailInput,
            annotations={
                "groupId": "get-email",
                "groupLabel": "Resend",
                "explanation": "Get email from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetEmail"

    def get_steps(self) -> dex.StepList[GetEmailInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
