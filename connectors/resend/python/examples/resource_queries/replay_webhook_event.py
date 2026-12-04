# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay webhook event in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ReplayWebhookEventInput,
    WebhookEvent,
    new_replay_webhook_event_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:replay-webhook-event group-label:"Resend"
# dex:explanation text:"Return the projected WebhookEvent."
class _CompleteReplayWebhookEvent(dex.Step[MutationResult[WebhookEvent]]):
    def get_step_type(self) -> str:
        return "ReturnReplayWebhookEvent"

    def execute(self, context: dex.Context, input: MutationResult[WebhookEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ReplayWebhookEventFlow(dex.Flow[ReplayWebhookEventInput]):
    """Replay webhook event in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteReplayWebhookEvent()
        self._action = new_replay_webhook_event_step(
            step_type="ReplayWebhookEvent",
            step_input_type=ReplayWebhookEventInput,
            annotations={
                "groupId": "replay-webhook-event",
                "groupLabel": "Resend",
                "explanation": "Replay webhook event in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            replayed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendReplayWebhookEvent"

    def get_steps(self) -> dex.StepList[ReplayWebhookEventInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
