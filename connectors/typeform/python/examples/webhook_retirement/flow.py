# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read the requested webhook, delete it, and list the remaining registrations."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.typeform import (
    Connection,
    DeletedWebhook,
    DeleteWebhookInput,
    GetWebhookInput,
    ListWebhooksInput,
    Webhook,
    WebhookList,
    new_delete_webhook_step,
    new_get_webhook_step,
    new_list_webhooks_step,
)

CONNECTION_NAME = "typeform-forms"


# dex:group group-id:webhooks group-label:"Webhook management"
# dex:explanation text:"Return the remaining webhook tags after deletion."
class RemainingWebhookTags(dex.Step[QueryResult[WebhookList]]):
    """Return webhook tags in Typeform's order."""

    def execute(self, context: dex.Context, input: QueryResult[WebhookList]) -> dex.StepDecision:
        """Complete with the remaining tags."""
        return dex.graceful_complete([hook.tag for hook in input.value.webhooks])


class RetireWebhookFlow(dex.Flow[GetWebhookInput]):
    """Remove the explicitly selected form webhook."""

    def __init__(self, connection: Connection) -> None:
        self.complete = RemainingWebhookTags()
        self.list_hooks = new_list_webhooks_step(
            step_type="ListRemainingWebhooks",
            step_input_type=MutationResult[DeletedWebhook],
            annotations={
                "groupId": "webhooks",
                "groupLabel": "Webhook management",
                "explanation": "List registrations on the same form after deletion.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda result: ListWebhooksInput(result.value.form_id),
            listed=self.complete,
        )
        self.delete_hook = new_delete_webhook_step(
            step_type="DeleteSelectedWebhook",
            step_input_type=QueryResult[Webhook],
            annotations={
                "groupId": "webhooks",
                "groupLabel": "Webhook management",
                "explanation": "Delete the webhook identified by the requested form and tag.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda result: DeleteWebhookInput(result.value.form_id, result.value.tag),
            deleted=self.list_hooks,
        )
        self.get_hook = new_get_webhook_step(
            step_type="GetSelectedWebhook",
            step_input_type=GetWebhookInput,
            annotations={
                "groupId": "webhooks",
                "groupLabel": "Webhook management",
                "explanation": "Read the named webhook from Typeform.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.delete_hook,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity."""
        return "TypeformRetireWebhookPython"

    def get_steps(self) -> dex.StepList[GetWebhookInput]:
        """Register all three operations and the completion Step."""
        return dex.StepList.start_step(self.get_hook).other_steps(
            self.delete_hook, self.list_hooks, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Declare the Flow persistence schema."""
        return dex.PersistenceSchema.of()
