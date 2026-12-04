# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update scheduled email in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    EmailReference,
    UpdateScheduledEmailInput,
    new_update_scheduled_email_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-scheduled-email group-label:"Resend"
# dex:explanation text:"Return the projected EmailReference."
class _CompleteUpdateScheduledEmail(dex.Step[MutationResult[EmailReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateScheduledEmail"

    def execute(self, context: dex.Context, input: MutationResult[EmailReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateScheduledEmailFlow(dex.Flow[UpdateScheduledEmailInput]):
    """Update scheduled email in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateScheduledEmail()
        self._action = new_update_scheduled_email_step(
            step_type="UpdateScheduledEmail",
            step_input_type=UpdateScheduledEmailInput,
            annotations={
                "groupId": "update-scheduled-email",
                "groupLabel": "Resend",
                "explanation": "Update scheduled email in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateScheduledEmail"

    def get_steps(self) -> dex.StepList[UpdateScheduledEmailInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
