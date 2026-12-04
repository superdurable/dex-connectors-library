# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update webhook in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    UpdateWebhookInput,
    WebhookReference,
    new_update_webhook_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-webhook group-label:"Resend"
# dex:explanation text:"Return the projected WebhookReference."
class _CompleteUpdateWebhook(dex.Step[MutationResult[WebhookReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateWebhook"

    def execute(self, context: dex.Context, input: MutationResult[WebhookReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateWebhookFlow(dex.Flow[UpdateWebhookInput]):
    """Update webhook in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateWebhook()
        self._action = new_update_webhook_step(
            step_type="UpdateWebhook",
            step_input_type=UpdateWebhookInput,
            annotations={
                "groupId": "update-webhook",
                "groupLabel": "Resend",
                "explanation": "Update webhook in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateWebhook"

    def get_steps(self) -> dex.StepList[UpdateWebhookInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
