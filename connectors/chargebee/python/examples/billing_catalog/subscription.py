# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first subscription on a Chargebee page."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.chargebee import (
    Connection,
    GetSubscriptionInput,
    ListSubscriptionsInput,
    SubscriptionPage,
    SubscriptionStatus,
    new_get_subscription_step,
    new_list_subscriptions_step,
)

CONNECTION_NAME = "chargebee"


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Select the first subscription on the requested page."
class SelectSubscription(dex.Step[QueryResult[SubscriptionPage]]):
    def get_step_type(self) -> str:
        return "SelectBillingSubscription"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionPage]) -> dex.StepDecision:
        if not input.value.subscriptions:
            return dex.graceful_complete()
        return dex.go_to(
            dex.StepRef("ReadBillingSubscription"), GetSubscriptionInput(input.value.subscriptions[0].id)
        )


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Return the selected subscription metadata."
class ReturnSubscription(dex.Step[QueryResult[SubscriptionStatus]]):
    def get_step_type(self) -> str:
        return "ReturnBillingSubscription"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class InspectSubscriptionFlow(dex.Flow[ListSubscriptionsInput]):
    """Return the first listed subscription's current metadata; an empty page completes without a result."""

    def __init__(self, connection: Connection) -> None:
        self.select = SelectSubscription()
        self.complete = ReturnSubscription()
        self.page = new_list_subscriptions_step(
            step_type="ListBillingSubscriptions",
            step_input_type=ListSubscriptionsInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Read the requested subscription page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            listed=self.select,
        )
        self.read = new_get_subscription_step(
            step_type="ReadBillingSubscription",
            step_input_type=GetSubscriptionInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Look up the subscription selected from the page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        return "PythonChargebeeInspectSubscription"

    def get_steps(self) -> dex.StepList[ListSubscriptionsInput]:
        return dex.StepList.start_step(self.page).other_steps(self.select, self.read, self.complete)
