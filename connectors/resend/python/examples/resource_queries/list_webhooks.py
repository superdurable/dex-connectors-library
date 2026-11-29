# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List webhooks from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, ListWebhooksInput, WebhookPage, new_list_webhooks_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-webhooks group-label:"Resend"
# dex:explanation text:"Return the projected WebhookPage."
class _CompleteListWebhooks(dex.Step[QueryResult[WebhookPage]]):
    def get_step_type(self) -> str:
        return "ReturnListWebhooks"

    def execute(self, context: dex.Context, input: QueryResult[WebhookPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListWebhooksFlow(dex.Flow[ListWebhooksInput]):
    """List webhooks from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListWebhooks()
        self._read = new_list_webhooks_step(
            step_type="ListWebhooks",
            step_input_type=ListWebhooksInput,
            annotations={
                "groupId": "list-webhooks",
                "groupLabel": "Resend",
                "explanation": "List webhooks from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListWebhooks"

    def get_steps(self) -> dex.StepList[ListWebhooksInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
