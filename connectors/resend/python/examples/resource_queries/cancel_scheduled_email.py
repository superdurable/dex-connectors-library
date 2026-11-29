# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Cancel scheduled email in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    CancelScheduledEmailInput,
    Connection,
    EmailReference,
    new_cancel_scheduled_email_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:cancel-scheduled-email group-label:"Resend"
# dex:explanation text:"Return the projected EmailReference."
class _CompleteCancelScheduledEmail(dex.Step[MutationResult[EmailReference]]):
    def get_step_type(self) -> str:
        return "ReturnCancelScheduledEmail"

    def execute(self, context: dex.Context, input: MutationResult[EmailReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelScheduledEmailFlow(dex.Flow[CancelScheduledEmailInput]):
    """Cancel scheduled email in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCancelScheduledEmail()
        self._action = new_cancel_scheduled_email_step(
            step_type="CancelScheduledEmail",
            step_input_type=CancelScheduledEmailInput,
            annotations={
                "groupId": "cancel-scheduled-email",
                "groupLabel": "Resend",
                "explanation": "Cancel scheduled email in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            cancelled=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCancelScheduledEmail"

    def get_steps(self) -> dex.StepList[CancelScheduledEmailInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
