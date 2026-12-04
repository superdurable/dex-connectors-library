# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get webhook from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetWebhookInput, Webhook, new_get_webhook_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-webhook group-label:"Resend"
# dex:explanation text:"Return the projected Webhook."
class _CompleteGetWebhook(dex.Step[QueryResult[Webhook]]):
    def get_step_type(self) -> str:
        return "ReturnGetWebhook"

    def execute(self, context: dex.Context, input: QueryResult[Webhook]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetWebhookFlow(dex.Flow[GetWebhookInput]):
    """Get webhook from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetWebhook()
        self._read = new_get_webhook_step(
            step_type="GetWebhook",
            step_input_type=GetWebhookInput,
            annotations={
                "groupId": "get-webhook",
                "groupLabel": "Resend",
                "explanation": "Get webhook from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetWebhook"

    def get_steps(self) -> dex.StepList[GetWebhookInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
