# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first commerce customer on a selected page."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    EcommerceCustomerMetadata,
    EcommerceCustomersPage,
    GetEcommerceCustomerInput,
    ListEcommerceCustomersInput,
    new_get_ecommerce_customer_step,
    new_list_ecommerce_customers_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class EcommerceCustomerPageSelection:
    """Select a zero-based offset and page size for the commerce customer inspection."""

    connection_id: str = field(default="", metadata={"dex_json_name": "connectionId"})
    external_id: str = field(default="", metadata={"dex_json_name": "externalId"})
    email: str = ""
    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class EcommerceCustomerInspection:
    """The selected commerce customer, or an empty result when the page has no rows."""

    record: EcommerceCustomerMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[EcommerceCustomerPageSelection]):
    def get_step_type(self) -> str:
        return "StartEcommerceCustomerPage"

    def execute(self, context: dex.Context, input: EcommerceCustomerPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListEcommerceCustomers"),
            ListEcommerceCustomersInput(
                connection_id=input.connection_id,
                external_id=input.external_id,
                email=input.email,
                offset=input.offset,
                limit=input.limit,
            ),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectEcommerceCustomer(dex.Step[QueryResult[EcommerceCustomersPage]]):
    def get_step_type(self) -> str:
        return "SelectEcommerceCustomer"

    def execute(self, context: dex.Context, input: QueryResult[EcommerceCustomersPage]) -> dex.StepDecision:
        if not input.value.customers:
            return dex.graceful_complete(EcommerceCustomerInspection())
        return dex.go_to(
            dex.StepRef("GetEcommerceCustomer"),
            GetEcommerceCustomerInput(customer_id=input.value.customers[0].id),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnEcommerceCustomer(dex.Step[QueryResult[EcommerceCustomerMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnEcommerceCustomer"

    def execute(
        self, context: dex.Context, input: QueryResult[EcommerceCustomerMetadata]
    ) -> dex.StepDecision:
        return dex.graceful_complete(EcommerceCustomerInspection(input.value))


class EcommerceCustomerInspectionFlow(dex.Flow[EcommerceCustomerPageSelection]):
    """List commerce customers and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectEcommerceCustomer()
        self.complete = _ReturnEcommerceCustomer()
        self.page = new_list_ecommerce_customers_step(
            step_type="ListEcommerceCustomers",
            step_input_type=ListEcommerceCustomersInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of commerce customers.",
            },
        )
        self.detail = new_get_ecommerce_customer_step(
            step_type="GetEcommerceCustomer",
            step_input_type=GetEcommerceCustomerInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected commerce customer by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignEcommerceCustomerInspectionPython"

    def get_steps(self) -> dex.StepList[EcommerceCustomerPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
