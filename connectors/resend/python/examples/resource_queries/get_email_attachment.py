# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get email attachment from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    EmailAttachment,
    GetEmailAttachmentInput,
    new_get_email_attachment_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-email-attachment group-label:"Resend"
# dex:explanation text:"Return the projected EmailAttachment."
class _CompleteGetEmailAttachment(dex.Step[QueryResult[EmailAttachment]]):
    def get_step_type(self) -> str:
        return "ReturnGetEmailAttachment"

    def execute(self, context: dex.Context, input: QueryResult[EmailAttachment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetEmailAttachmentFlow(dex.Flow[GetEmailAttachmentInput]):
    """Get email attachment from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetEmailAttachment()
        self._read = new_get_email_attachment_step(
            step_type="GetEmailAttachment",
            step_input_type=GetEmailAttachmentInput,
            annotations={
                "groupId": "get-email-attachment",
                "groupLabel": "Resend",
                "explanation": "Get email attachment from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetEmailAttachment"

    def get_steps(self) -> dex.StepList[GetEmailAttachmentInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
