# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable WooCommerce order, customer, and product Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.woocommerce import (
    Connection,
    CreateCustomerInput,
    CreateOrderInput,
    CreateProductInput,
    Customer,
    CustomerPage,
    DeleteCustomerInput,
    DeleteOrderInput,
    DeleteProductInput,
    GetCustomerInput,
    GetOrderInput,
    GetProductInput,
    ListCustomersInput,
    ListProductsInput,
    Order,
    Product,
    ProductPage,
    UpdateCustomerInput,
    UpdateOrderInput,
    UpdateProductInput,
    new_create_customer_step,
    new_create_order_step,
    new_create_product_step,
    new_delete_customer_step,
    new_delete_order_step,
    new_delete_product_step,
    new_get_customer_step,
    new_get_order_step,
    new_get_product_step,
    new_list_customers_step,
    new_list_products_step,
    new_update_customer_step,
    new_update_order_step,
    new_update_product_step,
)

CONNECTION_NAME = "woocommerce"


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the found result."
class _GetOrderCompleted(dex.Step[QueryResult[Order]]):
    def get_step_type(self) -> str:
        return "WooCommerceGetOrderCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrderFlow(dex.Flow[GetOrderInput]):
    """Read an order by its numeric ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrderCompleted()
        self._operation = new_get_order_step(
            step_type="WooCommerceGetOrder",
            step_input_type=GetOrderInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Read an order by its numeric ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceGetOrderPython"

    def get_steps(self) -> dex.StepList[GetOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the created result."
class _CreateOrderCompleted(dex.Step[MutationResult[Order]]):
    def get_step_type(self) -> str:
        return "WooCommerceCreateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOrderFlow(dex.Flow[CreateOrderInput]):
    """Create an order with product line items."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOrderCompleted()
        self._operation = new_create_order_step(
            step_type="WooCommerceCreateOrder",
            step_input_type=CreateOrderInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Create an order with product line items.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceCreateOrderPython"

    def get_steps(self) -> dex.StepList[CreateOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the updated result."
class _UpdateOrderCompleted(dex.Step[MutationResult[Order]]):
    def get_step_type(self) -> str:
        return "WooCommerceUpdateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOrderFlow(dex.Flow[UpdateOrderInput]):
    """Replace an order status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOrderCompleted()
        self._operation = new_update_order_step(
            step_type="WooCommerceUpdateOrder",
            step_input_type=UpdateOrderInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Replace an order status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceUpdateOrderPython"

    def get_steps(self) -> dex.StepList[UpdateOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the listed result."
class _ListCustomersCompleted(dex.Step[QueryResult[CustomerPage]]):
    def get_step_type(self) -> str:
        return "WooCommerceListCustomersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomersFlow(dex.Flow[ListCustomersInput]):
    """Read one page of customers."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomersCompleted()
        self._operation = new_list_customers_step(
            step_type="WooCommerceListCustomers",
            step_input_type=ListCustomersInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Read one page of customers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceListCustomersPython"

    def get_steps(self) -> dex.StepList[ListCustomersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the found result."
class _GetCustomerCompleted(dex.Step[QueryResult[Customer]]):
    def get_step_type(self) -> str:
        return "WooCommerceGetCustomerCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Customer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCustomerFlow(dex.Flow[GetCustomerInput]):
    """Read one customer by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCustomerCompleted()
        self._operation = new_get_customer_step(
            step_type="WooCommerceGetCustomer",
            step_input_type=GetCustomerInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Read one customer by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceGetCustomerPython"

    def get_steps(self) -> dex.StepList[GetCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the created result."
class _CreateCustomerCompleted(dex.Step[MutationResult[Customer]]):
    def get_step_type(self) -> str:
        return "WooCommerceCreateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Customer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomerFlow(dex.Flow[CreateCustomerInput]):
    """Create one WooCommerce customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomerCompleted()
        self._operation = new_create_customer_step(
            step_type="WooCommerceCreateCustomer",
            step_input_type=CreateCustomerInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Create one WooCommerce customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceCreateCustomerPython"

    def get_steps(self) -> dex.StepList[CreateCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the updated result."
class _UpdateCustomerCompleted(dex.Step[MutationResult[Customer]]):
    def get_step_type(self) -> str:
        return "WooCommerceUpdateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Customer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomerFlow(dex.Flow[UpdateCustomerInput]):
    """Replace a customer name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomerCompleted()
        self._operation = new_update_customer_step(
            step_type="WooCommerceUpdateCustomer",
            step_input_type=UpdateCustomerInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Replace a customer name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceUpdateCustomerPython"

    def get_steps(self) -> dex.StepList[UpdateCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the deleted result."
class _DeleteCustomerCompleted(dex.Step[MutationResult[Customer]]):
    def get_step_type(self) -> str:
        return "WooCommerceDeleteCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Customer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCustomerFlow(dex.Flow[DeleteCustomerInput]):
    """Permanently delete one customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCustomerCompleted()
        self._operation = new_delete_customer_step(
            step_type="WooCommerceDeleteCustomer",
            step_input_type=DeleteCustomerInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Permanently delete one customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceDeleteCustomerPython"

    def get_steps(self) -> dex.StepList[DeleteCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the listed result."
class _ListProductsCompleted(dex.Step[QueryResult[ProductPage]]):
    def get_step_type(self) -> str:
        return "WooCommerceListProductsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProductPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProductsFlow(dex.Flow[ListProductsInput]):
    """Read one page of products."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProductsCompleted()
        self._operation = new_list_products_step(
            step_type="WooCommerceListProducts",
            step_input_type=ListProductsInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Read one page of products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceListProductsPython"

    def get_steps(self) -> dex.StepList[ListProductsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the found result."
class _GetProductCompleted(dex.Step[QueryResult[Product]]):
    def get_step_type(self) -> str:
        return "WooCommerceGetProductCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Product]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProductFlow(dex.Flow[GetProductInput]):
    """Read one product by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProductCompleted()
        self._operation = new_get_product_step(
            step_type="WooCommerceGetProduct",
            step_input_type=GetProductInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Read one product by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceGetProductPython"

    def get_steps(self) -> dex.StepList[GetProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the created result."
class _CreateProductCompleted(dex.Step[MutationResult[Product]]):
    def get_step_type(self) -> str:
        return "WooCommerceCreateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Product]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProductFlow(dex.Flow[CreateProductInput]):
    """Create one simple product."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProductCompleted()
        self._operation = new_create_product_step(
            step_type="WooCommerceCreateProduct",
            step_input_type=CreateProductInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Create one simple product.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceCreateProductPython"

    def get_steps(self) -> dex.StepList[CreateProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the updated result."
class _UpdateProductCompleted(dex.Step[MutationResult[Product]]):
    def get_step_type(self) -> str:
        return "WooCommerceUpdateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Product]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProductFlow(dex.Flow[UpdateProductInput]):
    """Replace a product name and price."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProductCompleted()
        self._operation = new_update_product_step(
            step_type="WooCommerceUpdateProduct",
            step_input_type=UpdateProductInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Replace a product name and price.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceUpdateProductPython"

    def get_steps(self) -> dex.StepList[UpdateProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the deleted result."
class _DeleteProductCompleted(dex.Step[MutationResult[Product]]):
    def get_step_type(self) -> str:
        return "WooCommerceDeleteProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Product]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteProductFlow(dex.Flow[DeleteProductInput]):
    """Permanently delete one product."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteProductCompleted()
        self._operation = new_delete_product_step(
            step_type="WooCommerceDeleteProduct",
            step_input_type=DeleteProductInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Permanently delete one product.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceDeleteProductPython"

    def get_steps(self) -> dex.StepList[DeleteProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:woocommerce group-label:"WooCommerce"
# dex:explanation text:"Return the deleted result."
class _DeleteOrderCompleted(dex.Step[MutationResult[Order]]):
    def get_step_type(self) -> str:
        return "WooCommerceDeleteOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOrderFlow(dex.Flow[DeleteOrderInput]):
    """Permanently delete an order."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOrderCompleted()
        self._operation = new_delete_order_step(
            step_type="WooCommerceDeleteOrder",
            step_input_type=DeleteOrderInput,
            annotations={
                "groupId": "woocommerce",
                "groupLabel": "WooCommerce",
                "explanation": "Permanently delete an order.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WooCommerceDeleteOrderPython"

    def get_steps(self) -> dex.StepList[DeleteOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
