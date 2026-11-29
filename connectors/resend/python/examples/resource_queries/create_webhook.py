# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create webhook in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateWebhookInput,
    WebhookReference,
    new_create_webhook_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-webhook group-label:"Resend"
# dex:explanation text:"Return the projected WebhookReference."
class _CompleteCreateWebhook(dex.Step[MutationResult[WebhookReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateWebhook"

    def execute(self, context: dex.Context, input: MutationResult[WebhookReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateWebhookFlow(dex.Flow[CreateWebhookInput]):
    """Create webhook in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateWebhook()
        self._action = new_create_webhook_step(
            step_type="CreateWebhook",
            step_input_type=CreateWebhookInput,
            annotations={
                "groupId": "create-webhook",
                "groupLabel": "Resend",
                "explanation": "Create webhook in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateWebhook"

    def get_steps(self) -> dex.StepList[CreateWebhookInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
