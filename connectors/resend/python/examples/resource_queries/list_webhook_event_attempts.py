# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List webhook event attempts from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ListWebhookEventAttemptsInput,
    WebhookEventAttemptPage,
    new_list_webhook_event_attempts_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-webhook-event-attempts group-label:"Resend"
# dex:explanation text:"Return the projected WebhookEventAttemptPage."
class _CompleteListWebhookEventAttempts(dex.Step[QueryResult[WebhookEventAttemptPage]]):
    def get_step_type(self) -> str:
        return "ReturnListWebhookEventAttempts"

    def execute(self, context: dex.Context, input: QueryResult[WebhookEventAttemptPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListWebhookEventAttemptsFlow(dex.Flow[ListWebhookEventAttemptsInput]):
    """List webhook event attempts from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListWebhookEventAttempts()
        self._read = new_list_webhook_event_attempts_step(
            step_type="ListWebhookEventAttempts",
            step_input_type=ListWebhookEventAttemptsInput,
            annotations={
                "groupId": "list-webhook-event-attempts",
                "groupLabel": "Resend",
                "explanation": "List webhook event attempts from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListWebhookEventAttempts"

    def get_steps(self) -> dex.StepList[ListWebhookEventAttemptsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
