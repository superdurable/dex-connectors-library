# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first customer on a Chargebee page."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.chargebee import (
    Connection,
    CustomerIdentity,
    CustomerPage,
    GetCustomerInput,
    ListCustomersInput,
    new_get_customer_step,
    new_list_customers_step,
)

CONNECTION_NAME = "chargebee"


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Select the first customer on the requested page."
class SelectCustomer(dex.Step[QueryResult[CustomerPage]]):
    def get_step_type(self) -> str:
        return "SelectBillingCustomer"

    def execute(self, context: dex.Context, input: QueryResult[CustomerPage]) -> dex.StepDecision:
        if not input.value.customers:
            return dex.graceful_complete()
        return dex.go_to(dex.StepRef("ReadBillingCustomer"), GetCustomerInput(input.value.customers[0].id))


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Return the selected customer metadata."
class ReturnCustomer(dex.Step[QueryResult[CustomerIdentity]]):
    def get_step_type(self) -> str:
        return "ReturnBillingCustomer"

    def execute(self, context: dex.Context, input: QueryResult[CustomerIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class InspectCustomerFlow(dex.Flow[ListCustomersInput]):
    """Return the first listed customer's current metadata; an empty page completes without a result."""

    def __init__(self, connection: Connection) -> None:
        self.select = SelectCustomer()
        self.complete = ReturnCustomer()
        self.page = new_list_customers_step(
            step_type="ListBillingCustomers",
            step_input_type=ListCustomersInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Read the requested customer page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            listed=self.select,
        )
        self.read = new_get_customer_step(
            step_type="ReadBillingCustomer",
            step_input_type=GetCustomerInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Look up the customer selected from the page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        return "PythonChargebeeInspectCustomer"

    def get_steps(self) -> dex.StepList[ListCustomersInput]:
        return dex.StepList.start_step(self.page).other_steps(self.select, self.read, self.complete)
