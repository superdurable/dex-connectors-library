# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List email attachments from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    EmailAttachmentPage,
    ListEmailAttachmentsInput,
    new_list_email_attachments_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-email-attachments group-label:"Resend"
# dex:explanation text:"Return the projected EmailAttachmentPage."
class _CompleteListEmailAttachments(dex.Step[QueryResult[EmailAttachmentPage]]):
    def get_step_type(self) -> str:
        return "ReturnListEmailAttachments"

    def execute(self, context: dex.Context, input: QueryResult[EmailAttachmentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListEmailAttachmentsFlow(dex.Flow[ListEmailAttachmentsInput]):
    """List email attachments from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListEmailAttachments()
        self._read = new_list_email_attachments_step(
            step_type="ListEmailAttachments",
            step_input_type=ListEmailAttachmentsInput,
            annotations={
                "groupId": "list-email-attachments",
                "groupLabel": "Resend",
                "explanation": "List email attachments from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListEmailAttachments"

    def get_steps(self) -> dex.StepList[ListEmailAttachmentsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
