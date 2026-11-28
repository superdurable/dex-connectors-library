# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first commerce order on a selected page."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    EcommerceOrderMetadata,
    EcommerceOrdersPage,
    GetEcommerceOrderInput,
    ListEcommerceOrdersInput,
    new_get_ecommerce_order_step,
    new_list_ecommerce_orders_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class EcommerceOrderPageSelection:
    """Select a zero-based offset and page size for the commerce order inspection."""

    connection_id: str = field(default="", metadata={"dex_json_name": "connectionId"})
    external_id: str = field(default="", metadata={"dex_json_name": "externalId"})
    email: str = ""
    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class EcommerceOrderInspection:
    """The selected commerce order, or an empty result when the page has no rows."""

    record: EcommerceOrderMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[EcommerceOrderPageSelection]):
    def get_step_type(self) -> str:
        return "StartEcommerceOrderPage"

    def execute(self, context: dex.Context, input: EcommerceOrderPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListEcommerceOrders"),
            ListEcommerceOrdersInput(
                connection_id=input.connection_id,
                external_id=input.external_id,
                email=input.email,
                offset=input.offset,
                limit=input.limit,
            ),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectEcommerceOrder(dex.Step[QueryResult[EcommerceOrdersPage]]):
    def get_step_type(self) -> str:
        return "SelectEcommerceOrder"

    def execute(self, context: dex.Context, input: QueryResult[EcommerceOrdersPage]) -> dex.StepDecision:
        if not input.value.orders:
            return dex.graceful_complete(EcommerceOrderInspection())
        return dex.go_to(
            dex.StepRef("GetEcommerceOrder"), GetEcommerceOrderInput(order_id=input.value.orders[0].id)
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnEcommerceOrder(dex.Step[QueryResult[EcommerceOrderMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnEcommerceOrder"

    def execute(self, context: dex.Context, input: QueryResult[EcommerceOrderMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(EcommerceOrderInspection(input.value))


class EcommerceOrderInspectionFlow(dex.Flow[EcommerceOrderPageSelection]):
    """List commerce orders and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectEcommerceOrder()
        self.complete = _ReturnEcommerceOrder()
        self.page = new_list_ecommerce_orders_step(
            step_type="ListEcommerceOrders",
            step_input_type=ListEcommerceOrdersInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of commerce orders.",
            },
        )
        self.detail = new_get_ecommerce_order_step(
            step_type="GetEcommerceOrder",
            step_input_type=GetEcommerceOrderInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected commerce order by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignEcommerceOrderInspectionPython"

    def get_steps(self) -> dex.StepList[EcommerceOrderPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
