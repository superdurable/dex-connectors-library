# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete webhook in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeletedWebhook, DeleteWebhookInput, new_delete_webhook_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-webhook group-label:"Resend"
# dex:explanation text:"Return the projected DeletedWebhook."
class _CompleteDeleteWebhook(dex.Step[MutationResult[DeletedWebhook]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteWebhook"

    def execute(self, context: dex.Context, input: MutationResult[DeletedWebhook]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteWebhookFlow(dex.Flow[DeleteWebhookInput]):
    """Delete webhook in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteWebhook()
        self._delete = new_delete_webhook_step(
            step_type="DeleteWebhook",
            step_input_type=DeleteWebhookInput,
            annotations={
                "groupId": "delete-webhook",
                "groupLabel": "Resend",
                "explanation": "Delete webhook in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteWebhook"

    def get_steps(self) -> dex.StepList[DeleteWebhookInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
