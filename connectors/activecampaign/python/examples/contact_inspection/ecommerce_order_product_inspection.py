# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first order product on a selected page."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    EcommerceOrderProductMetadata,
    EcommerceOrderProductsPage,
    GetEcommerceOrderProductInput,
    ListEcommerceOrderProductsInput,
    ListProductsForEcommerceOrderInput,
    new_get_ecommerce_order_product_step,
    new_list_ecommerce_order_products_step,
    new_list_products_for_ecommerce_order_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class EcommerceOrderProductPageSelection:
    """Select a zero-based offset and page size for the order product inspection."""

    order_id: str = field(default="", metadata={"dex_json_name": "orderId"})
    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class EcommerceOrderProductInspection:
    """The selected order product, or an empty result when the page has no rows."""

    record: EcommerceOrderProductMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[EcommerceOrderProductPageSelection]):
    def get_step_type(self) -> str:
        return "StartEcommerceOrderProductPage"

    def execute(self, context: dex.Context, input: EcommerceOrderProductPageSelection) -> dex.StepDecision:
        if input.order_id:
            return dex.go_to(
                dex.StepRef("ListProductsForEcommerceOrder"),
                ListProductsForEcommerceOrderInput(
                    order_id=input.order_id, offset=input.offset, limit=input.limit
                ),
            )
        return dex.go_to(
            dex.StepRef("ListEcommerceOrderProducts"),
            ListEcommerceOrderProductsInput(offset=input.offset, limit=input.limit),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectEcommerceOrderProduct(dex.Step[QueryResult[EcommerceOrderProductsPage]]):
    def get_step_type(self) -> str:
        return "SelectEcommerceOrderProduct"

    def execute(
        self, context: dex.Context, input: QueryResult[EcommerceOrderProductsPage]
    ) -> dex.StepDecision:
        if not input.value.products:
            return dex.graceful_complete(EcommerceOrderProductInspection())
        return dex.go_to(
            dex.StepRef("GetEcommerceOrderProduct"),
            GetEcommerceOrderProductInput(product_id=input.value.products[0].id),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnEcommerceOrderProduct(dex.Step[QueryResult[EcommerceOrderProductMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnEcommerceOrderProduct"

    def execute(
        self, context: dex.Context, input: QueryResult[EcommerceOrderProductMetadata]
    ) -> dex.StepDecision:
        return dex.graceful_complete(EcommerceOrderProductInspection(input.value))


class EcommerceOrderProductInspectionFlow(dex.Flow[EcommerceOrderProductPageSelection]):
    """List order products and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectEcommerceOrderProduct()
        self.complete = _ReturnEcommerceOrderProduct()
        self.page = new_list_ecommerce_order_products_step(
            step_type="ListEcommerceOrderProducts",
            step_input_type=ListEcommerceOrderProductsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of order products.",
            },
        )
        self.order_products = new_list_products_for_ecommerce_order_step(
            step_type="ListProductsForEcommerceOrder",
            step_input_type=ListProductsForEcommerceOrderInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read line items belonging to the selected order.",
            },
        )
        self.detail = new_get_ecommerce_order_product_step(
            step_type="GetEcommerceOrderProduct",
            step_input_type=GetEcommerceOrderProductInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected order product by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignEcommerceOrderProductInspectionPython"

    def get_steps(self) -> dex.StepList[EcommerceOrderProductPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.order_products, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
