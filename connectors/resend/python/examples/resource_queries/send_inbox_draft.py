# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Send inbox draft in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    SendInboxDraftInput,
    SentInboxDraft,
    new_send_inbox_draft_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:send-inbox-draft group-label:"Resend"
# dex:explanation text:"Return the projected SentInboxDraft."
class _CompleteSendInboxDraft(dex.Step[MutationResult[SentInboxDraft]]):
    def get_step_type(self) -> str:
        return "ReturnSendInboxDraft"

    def execute(self, context: dex.Context, input: MutationResult[SentInboxDraft]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendInboxDraftFlow(dex.Flow[SendInboxDraftInput]):
    """Send inbox draft in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteSendInboxDraft()
        self._action = new_send_inbox_draft_step(
            step_type="SendInboxDraft",
            step_input_type=SendInboxDraftInput,
            annotations={
                "groupId": "send-inbox-draft",
                "groupLabel": "Resend",
                "explanation": "Send inbox draft in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendSendInboxDraft"

    def get_steps(self) -> dex.StepList[SendInboxDraftInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
