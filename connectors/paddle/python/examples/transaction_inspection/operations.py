# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Paddle metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.paddle import (
    Connection,
    CustomerIDInput,
    CustomerPage,
    DiscountIDInput,
    DiscountPage,
    ListCustomersInput,
    ListDiscountsInput,
    ListPricesInput,
    ListProductsInput,
    ListSubscriptionsInput,
    ListTransactionsInput,
    PaddleCustomer,
    PaddleDiscount,
    PaddlePrice,
    PaddleProduct,
    PaddleSubscription,
    PriceIDInput,
    PricePage,
    ProductIDInput,
    ProductPage,
    SubscriptionIDInput,
    SubscriptionPage,
    TransactionPage,
    new_get_customer_step,
    new_get_discount_step,
    new_get_price_step,
    new_get_product_step,
    new_get_subscription_step,
    new_list_customers_step,
    new_list_discounts_step,
    new_list_prices_step,
    new_list_products_step,
    new_list_subscriptions_step,
    new_list_transactions_step,
)

CONNECTION_NAME = "paddle"


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ListCustomersCompleted(dex.Step[QueryResult[CustomerPage]]):
    def get_step_type(self) -> str:
        return "PaddleListCustomersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomersFlow(dex.Flow[ListCustomersInput]):
    """List Paddle customers."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomersCompleted()
        self._operation = new_list_customers_step(
            step_type="PaddleListCustomers",
            step_input_type=ListCustomersInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "List Paddle customers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleListCustomersPython"

    def get_steps(self) -> dex.StepList[ListCustomersInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _GetCustomerCompleted(dex.Step[QueryResult[PaddleCustomer]]):
    def get_step_type(self) -> str:
        return "PaddleGetCustomerCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaddleCustomer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCustomerFlow(dex.Flow[CustomerIDInput]):
    """Read Paddle customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCustomerCompleted()
        self._operation = new_get_customer_step(
            step_type="PaddleGetCustomer",
            step_input_type=CustomerIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Read Paddle customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleGetCustomerPython"

    def get_steps(self) -> dex.StepList[CustomerIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ListDiscountsCompleted(dex.Step[QueryResult[DiscountPage]]):
    def get_step_type(self) -> str:
        return "PaddleListDiscountsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DiscountPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListDiscountsFlow(dex.Flow[ListDiscountsInput]):
    """List Paddle discounts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListDiscountsCompleted()
        self._operation = new_list_discounts_step(
            step_type="PaddleListDiscounts",
            step_input_type=ListDiscountsInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "List Paddle discounts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleListDiscountsPython"

    def get_steps(self) -> dex.StepList[ListDiscountsInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _GetDiscountCompleted(dex.Step[QueryResult[PaddleDiscount]]):
    def get_step_type(self) -> str:
        return "PaddleGetDiscountCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaddleDiscount]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDiscountFlow(dex.Flow[DiscountIDInput]):
    """Read Paddle discount."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetDiscountCompleted()
        self._operation = new_get_discount_step(
            step_type="PaddleGetDiscount",
            step_input_type=DiscountIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Read Paddle discount.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleGetDiscountPython"

    def get_steps(self) -> dex.StepList[DiscountIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ListProductsCompleted(dex.Step[QueryResult[ProductPage]]):
    def get_step_type(self) -> str:
        return "PaddleListProductsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProductPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProductsFlow(dex.Flow[ListProductsInput]):
    """List Paddle products."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProductsCompleted()
        self._operation = new_list_products_step(
            step_type="PaddleListProducts",
            step_input_type=ListProductsInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "List Paddle products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleListProductsPython"

    def get_steps(self) -> dex.StepList[ListProductsInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _GetProductCompleted(dex.Step[QueryResult[PaddleProduct]]):
    def get_step_type(self) -> str:
        return "PaddleGetProductCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaddleProduct]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProductFlow(dex.Flow[ProductIDInput]):
    """Read Paddle product."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProductCompleted()
        self._operation = new_get_product_step(
            step_type="PaddleGetProduct",
            step_input_type=ProductIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Read Paddle product.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleGetProductPython"

    def get_steps(self) -> dex.StepList[ProductIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ListPricesCompleted(dex.Step[QueryResult[PricePage]]):
    def get_step_type(self) -> str:
        return "PaddleListPricesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PricePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPricesFlow(dex.Flow[ListPricesInput]):
    """List Paddle prices."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPricesCompleted()
        self._operation = new_list_prices_step(
            step_type="PaddleListPrices",
            step_input_type=ListPricesInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "List Paddle prices.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleListPricesPython"

    def get_steps(self) -> dex.StepList[ListPricesInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _GetPriceCompleted(dex.Step[QueryResult[PaddlePrice]]):
    def get_step_type(self) -> str:
        return "PaddleGetPriceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaddlePrice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPriceFlow(dex.Flow[PriceIDInput]):
    """Read Paddle price."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPriceCompleted()
        self._operation = new_get_price_step(
            step_type="PaddleGetPrice",
            step_input_type=PriceIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Read Paddle price.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleGetPricePython"

    def get_steps(self) -> dex.StepList[PriceIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ListTransactionsCompleted(dex.Step[QueryResult[TransactionPage]]):
    def get_step_type(self) -> str:
        return "PaddleListTransactionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TransactionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTransactionsFlow(dex.Flow[ListTransactionsInput]):
    """List Paddle transactions."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTransactionsCompleted()
        self._operation = new_list_transactions_step(
            step_type="PaddleListTransactions",
            step_input_type=ListTransactionsInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "List Paddle transactions.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleListTransactionsPython"

    def get_steps(self) -> dex.StepList[ListTransactionsInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ListSubscriptionsCompleted(dex.Step[QueryResult[SubscriptionPage]]):
    def get_step_type(self) -> str:
        return "PaddleListSubscriptionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscriptionsFlow(dex.Flow[ListSubscriptionsInput]):
    """List Paddle subscriptions."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscriptionsCompleted()
        self._operation = new_list_subscriptions_step(
            step_type="PaddleListSubscriptions",
            step_input_type=ListSubscriptionsInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "List Paddle subscriptions.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleListSubscriptionsPython"

    def get_steps(self) -> dex.StepList[ListSubscriptionsInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _GetSubscriptionCompleted(dex.Step[QueryResult[PaddleSubscription]]):
    def get_step_type(self) -> str:
        return "PaddleGetSubscriptionCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaddleSubscription]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubscriptionFlow(dex.Flow[SubscriptionIDInput]):
    """Read Paddle subscription."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubscriptionCompleted()
        self._operation = new_get_subscription_step(
            step_type="PaddleGetSubscription",
            step_input_type=SubscriptionIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Read Paddle subscription.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleGetSubscriptionPython"

    def get_steps(self) -> dex.StepList[SubscriptionIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
