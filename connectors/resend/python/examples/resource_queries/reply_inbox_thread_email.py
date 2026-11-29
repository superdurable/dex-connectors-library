# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Reply inbox thread email in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ReplyInboxThreadEmailInput,
    SentInboxThreadEmail,
    new_reply_inbox_thread_email_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:reply-inbox-thread-email group-label:"Resend"
# dex:explanation text:"Return the projected SentInboxThreadEmail."
class _CompleteReplyInboxThreadEmail(dex.Step[MutationResult[SentInboxThreadEmail]]):
    def get_step_type(self) -> str:
        return "ReturnReplyInboxThreadEmail"

    def execute(self, context: dex.Context, input: MutationResult[SentInboxThreadEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ReplyInboxThreadEmailFlow(dex.Flow[ReplyInboxThreadEmailInput]):
    """Reply inbox thread email in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteReplyInboxThreadEmail()
        self._action = new_reply_inbox_thread_email_step(
            step_type="ReplyInboxThreadEmail",
            step_input_type=ReplyInboxThreadEmailInput,
            annotations={
                "groupId": "reply-inbox-thread-email",
                "groupLabel": "Resend",
                "explanation": "Reply inbox thread email in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendReplyInboxThreadEmail"

    def get_steps(self) -> dex.StepList[ReplyInboxThreadEmailInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
