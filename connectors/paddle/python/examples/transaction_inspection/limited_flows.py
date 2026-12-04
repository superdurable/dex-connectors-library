# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Paddle metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.paddle import (
    Connection,
    CreateCustomerInput,
    CreateDiscountInput,
    CreatePriceInput,
    CreateProductInput,
    CreateTransactionInput,
    PaddleCustomer,
    PaddleDiscount,
    PaddlePrice,
    PaddleProduct,
    TransactionStatus,
    new_create_customer_step,
    new_create_discount_step,
    new_create_price_step,
    new_create_product_step,
    new_create_transaction_step,
)

CONNECTION_NAME = "paddle"


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _CreateCustomerCompleted(dex.Step[MutationResult[PaddleCustomer]]):
    def get_step_type(self) -> str:
        return "PaddleCreateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleCustomer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomerFlow(dex.Flow[CreateCustomerInput]):
    """Create a Paddle customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomerCompleted()
        self._operation = new_create_customer_step(
            step_type="PaddleCreateCustomer",
            step_input_type=CreateCustomerInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Create a Paddle customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleCreateCustomerPython"

    def get_steps(self) -> dex.StepList[CreateCustomerInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _CreateDiscountCompleted(dex.Step[MutationResult[PaddleDiscount]]):
    def get_step_type(self) -> str:
        return "PaddleCreateDiscountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleDiscount]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDiscountFlow(dex.Flow[CreateDiscountInput]):
    """Create a Paddle discount."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDiscountCompleted()
        self._operation = new_create_discount_step(
            step_type="PaddleCreateDiscount",
            step_input_type=CreateDiscountInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Create a Paddle discount.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleCreateDiscountPython"

    def get_steps(self) -> dex.StepList[CreateDiscountInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _CreateProductCompleted(dex.Step[MutationResult[PaddleProduct]]):
    def get_step_type(self) -> str:
        return "PaddleCreateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleProduct]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProductFlow(dex.Flow[CreateProductInput]):
    """Create a Paddle product."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProductCompleted()
        self._operation = new_create_product_step(
            step_type="PaddleCreateProduct",
            step_input_type=CreateProductInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Create a Paddle product.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleCreateProductPython"

    def get_steps(self) -> dex.StepList[CreateProductInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _CreatePriceCompleted(dex.Step[MutationResult[PaddlePrice]]):
    def get_step_type(self) -> str:
        return "PaddleCreatePriceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddlePrice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePriceFlow(dex.Flow[CreatePriceInput]):
    """Create a Paddle price."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePriceCompleted()
        self._operation = new_create_price_step(
            step_type="PaddleCreatePrice",
            step_input_type=CreatePriceInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Create a Paddle price.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleCreatePricePython"

    def get_steps(self) -> dex.StepList[CreatePriceInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _CreateTransactionCompleted(dex.Step[MutationResult[TransactionStatus]]):
    def get_step_type(self) -> str:
        return "PaddleCreateTransactionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransactionStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTransactionFlow(dex.Flow[CreateTransactionInput]):
    """Create a draft Paddle transaction."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTransactionCompleted()
        self._operation = new_create_transaction_step(
            step_type="PaddleCreateTransaction",
            step_input_type=CreateTransactionInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Create a draft Paddle transaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleCreateTransactionPython"

    def get_steps(self) -> dex.StepList[CreateTransactionInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
