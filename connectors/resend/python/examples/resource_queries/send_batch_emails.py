# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Send an ordered email batch through Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    SendBatchEmailsInput,
    SentEmailPage,
    new_send_batch_emails_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:send-batch-emails group-label:"Resend"
# dex:explanation text:"Return the projected SentEmailPage."
class _CompleteSendBatchEmails(dex.Step[MutationResult[SentEmailPage]]):
    def get_step_type(self) -> str:
        return "ReturnSendBatchEmails"

    def execute(self, context: dex.Context, input: MutationResult[SentEmailPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendBatchEmailsFlow(dex.Flow[SendBatchEmailsInput]):
    """Send an ordered email batch through Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteSendBatchEmails()
        self._action = new_send_batch_emails_step(
            step_type="SendBatchEmails",
            step_input_type=SendBatchEmailsInput,
            annotations={
                "groupId": "send-batch-emails",
                "groupLabel": "Resend",
                "explanation": "Send an ordered email batch through Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendSendBatchEmails"

    def get_steps(self) -> dex.StepList[SendBatchEmailsInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
