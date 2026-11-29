# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List webhook events from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ListWebhookEventsInput,
    WebhookEventPage,
    new_list_webhook_events_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-webhook-events group-label:"Resend"
# dex:explanation text:"Return the projected WebhookEventPage."
class _CompleteListWebhookEvents(dex.Step[QueryResult[WebhookEventPage]]):
    def get_step_type(self) -> str:
        return "ReturnListWebhookEvents"

    def execute(self, context: dex.Context, input: QueryResult[WebhookEventPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListWebhookEventsFlow(dex.Flow[ListWebhookEventsInput]):
    """List webhook events from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListWebhookEvents()
        self._read = new_list_webhook_events_step(
            step_type="ListWebhookEvents",
            step_input_type=ListWebhookEventsInput,
            annotations={
                "groupId": "list-webhook-events",
                "groupLabel": "Resend",
                "explanation": "List webhook events from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListWebhookEvents"

    def get_steps(self) -> dex.StepList[ListWebhookEventsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
