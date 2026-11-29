# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Forward inbox thread email in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ForwardInboxThreadEmailInput,
    SentInboxThreadEmail,
    new_forward_inbox_thread_email_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:forward-inbox-thread-email group-label:"Resend"
# dex:explanation text:"Return the projected SentInboxThreadEmail."
class _CompleteForwardInboxThreadEmail(dex.Step[MutationResult[SentInboxThreadEmail]]):
    def get_step_type(self) -> str:
        return "ReturnForwardInboxThreadEmail"

    def execute(self, context: dex.Context, input: MutationResult[SentInboxThreadEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ForwardInboxThreadEmailFlow(dex.Flow[ForwardInboxThreadEmailInput]):
    """Forward inbox thread email in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteForwardInboxThreadEmail()
        self._action = new_forward_inbox_thread_email_step(
            step_type="ForwardInboxThreadEmail",
            step_input_type=ForwardInboxThreadEmailInput,
            annotations={
                "groupId": "forward-inbox-thread-email",
                "groupLabel": "Resend",
                "explanation": "Forward inbox thread email in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendForwardInboxThreadEmail"

    def get_steps(self) -> dex.StepList[ForwardInboxThreadEmailInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
