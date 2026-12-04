# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get webhook event from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetWebhookEventInput, WebhookEvent, new_get_webhook_event_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-webhook-event group-label:"Resend"
# dex:explanation text:"Return the projected WebhookEvent."
class _CompleteGetWebhookEvent(dex.Step[QueryResult[WebhookEvent]]):
    def get_step_type(self) -> str:
        return "ReturnGetWebhookEvent"

    def execute(self, context: dex.Context, input: QueryResult[WebhookEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetWebhookEventFlow(dex.Flow[GetWebhookEventInput]):
    """Get webhook event from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetWebhookEvent()
        self._read = new_get_webhook_event_step(
            step_type="GetWebhookEvent",
            step_input_type=GetWebhookEventInput,
            annotations={
                "groupId": "get-webhook-event",
                "groupLabel": "Resend",
                "explanation": "Get webhook event from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetWebhookEvent"

    def get_steps(self) -> dex.StepList[GetWebhookEventInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
