# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Shopify order and product Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.shopify import (
    Connection,
    CountOrdersInput,
    CreateOrderInput,
    CreateProductInput,
    DeletedOrder,
    DeletedProduct,
    DeleteOrderInput,
    DeleteProductInput,
    GetProductInput,
    ListOrdersInput,
    ListProductsInput,
    Order,
    OrderCount,
    OrderPage,
    Product,
    ProductPage,
    UpdateOrderInput,
    UpdateProductInput,
    new_count_orders_step,
    new_create_order_step,
    new_create_product_step,
    new_delete_order_step,
    new_delete_product_step,
    new_get_product_step,
    new_list_orders_step,
    new_list_products_step,
    new_update_order_step,
    new_update_product_step,
)

CONNECTION_NAME = "shopify"


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the listed result."
class _ListOrdersCompleted(dex.Step[QueryResult[OrderPage]]):
    def get_step_type(self) -> str:
        return "ShopifyListOrdersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrderPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrdersFlow(dex.Flow[ListOrdersInput]):
    """Read a filtered page of Shopify orders and its next cursor."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrdersCompleted()
        self._operation = new_list_orders_step(
            step_type="ShopifyListOrders",
            step_input_type=ListOrdersInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Read a filtered page of Shopify orders and its next cursor.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyListOrdersPython"

    def get_steps(self) -> dex.StepList[ListOrdersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the counted result."
class _CountOrdersCompleted(dex.Step[QueryResult[OrderCount]]):
    def get_step_type(self) -> str:
        return "ShopifyCountOrdersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrderCount]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CountOrdersFlow(dex.Flow[CountOrdersInput]):
    """Count Shopify orders with an optional status filter."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CountOrdersCompleted()
        self._operation = new_count_orders_step(
            step_type="ShopifyCountOrders",
            step_input_type=CountOrdersInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Count Shopify orders with an optional status filter.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            counted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyCountOrdersPython"

    def get_steps(self) -> dex.StepList[CountOrdersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the created result."
class _CreateOrderCompleted(dex.Step[MutationResult[Order]]):
    def get_step_type(self) -> str:
        return "ShopifyCreateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOrderFlow(dex.Flow[CreateOrderInput]):
    """Create an unpaid Shopify order without sending a receipt."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOrderCompleted()
        self._operation = new_create_order_step(
            step_type="ShopifyCreateOrder",
            step_input_type=CreateOrderInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Create an unpaid Shopify order without sending a receipt.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyCreateOrderPython"

    def get_steps(self) -> dex.StepList[CreateOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the updated result."
class _UpdateOrderCompleted(dex.Step[MutationResult[Order]]):
    def get_step_type(self) -> str:
        return "ShopifyUpdateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOrderFlow(dex.Flow[UpdateOrderInput]):
    """Replace an order note and tags. Requires write_orders."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOrderCompleted()
        self._operation = new_update_order_step(
            step_type="ShopifyUpdateOrder",
            step_input_type=UpdateOrderInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Replace an order note and tags. Requires write_orders.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyUpdateOrderPython"

    def get_steps(self) -> dex.StepList[UpdateOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the deleted result."
class _DeleteOrderCompleted(dex.Step[MutationResult[DeletedOrder]]):
    def get_step_type(self) -> str:
        return "ShopifyDeleteOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedOrder]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOrderFlow(dex.Flow[DeleteOrderInput]):
    """Delete one order. Requires write_orders."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOrderCompleted()
        self._operation = new_delete_order_step(
            step_type="ShopifyDeleteOrder",
            step_input_type=DeleteOrderInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Delete one order. Requires write_orders.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyDeleteOrderPython"

    def get_steps(self) -> dex.StepList[DeleteOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the found result."
class _GetProductCompleted(dex.Step[QueryResult[Product]]):
    def get_step_type(self) -> str:
        return "ShopifyGetProductCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Product]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProductFlow(dex.Flow[GetProductInput]):
    """Read one Shopify product. Requires read_products or write_products."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProductCompleted()
        self._operation = new_get_product_step(
            step_type="ShopifyGetProduct",
            step_input_type=GetProductInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Read one Shopify product. Requires read_products or write_products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyGetProductPython"

    def get_steps(self) -> dex.StepList[GetProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the listed result."
class _ListProductsCompleted(dex.Step[QueryResult[ProductPage]]):
    def get_step_type(self) -> str:
        return "ShopifyListProductsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProductPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProductsFlow(dex.Flow[ListProductsInput]):
    """Read a filtered Shopify product page and its next cursor."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProductsCompleted()
        self._operation = new_list_products_step(
            step_type="ShopifyListProducts",
            step_input_type=ListProductsInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Read a filtered Shopify product page and its next cursor.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyListProductsPython"

    def get_steps(self) -> dex.StepList[ListProductsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the created result."
class _CreateProductCompleted(dex.Step[MutationResult[Product]]):
    def get_step_type(self) -> str:
        return "ShopifyCreateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Product]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProductFlow(dex.Flow[CreateProductInput]):
    """Create a Shopify product. Requires write_products."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProductCompleted()
        self._operation = new_create_product_step(
            step_type="ShopifyCreateProduct",
            step_input_type=CreateProductInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Create a Shopify product. Requires write_products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyCreateProductPython"

    def get_steps(self) -> dex.StepList[CreateProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the updated result."
class _UpdateProductCompleted(dex.Step[MutationResult[Product]]):
    def get_step_type(self) -> str:
        return "ShopifyUpdateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Product]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProductFlow(dex.Flow[UpdateProductInput]):
    """Replace selected Shopify product fields. Requires write_products."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProductCompleted()
        self._operation = new_update_product_step(
            step_type="ShopifyUpdateProduct",
            step_input_type=UpdateProductInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Replace selected Shopify product fields. Requires write_products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyUpdateProductPython"

    def get_steps(self) -> dex.StepList[UpdateProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:shopify group-label:"Shopify"
# dex:explanation text:"Return the deleted result."
class _DeleteProductCompleted(dex.Step[MutationResult[DeletedProduct]]):
    def get_step_type(self) -> str:
        return "ShopifyDeleteProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedProduct]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteProductFlow(dex.Flow[DeleteProductInput]):
    """Delete one Shopify product. Requires write_products."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteProductCompleted()
        self._operation = new_delete_product_step(
            step_type="ShopifyDeleteProduct",
            step_input_type=DeleteProductInput,
            annotations={
                "groupId": "shopify",
                "groupLabel": "Shopify",
                "explanation": "Delete one Shopify product. Requires write_products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ShopifyDeleteProductPython"

    def get_steps(self) -> dex.StepList[DeleteProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
