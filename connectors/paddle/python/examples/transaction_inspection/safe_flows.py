# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Paddle metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.paddle import (
    Connection,
    CustomerIDInput,
    DiscountIDInput,
    GetTransactionInput,
    PaddleCustomer,
    PaddleDiscount,
    PaddlePrice,
    PaddleProduct,
    PaddleSubscription,
    PriceIDInput,
    ProductIDInput,
    SetNextBillingDateInput,
    TransactionStatus,
    UpdateCustomerInput,
    UpdateDiscountInput,
    UpdatePriceInput,
    UpdateProductInput,
    UpdateTransactionInput,
    new_archive_customer_step,
    new_archive_discount_step,
    new_archive_price_step,
    new_archive_product_step,
    new_cancel_transaction_step,
    new_set_next_billing_date_step,
    new_update_customer_step,
    new_update_discount_step,
    new_update_price_step,
    new_update_product_step,
    new_update_transaction_step,
)

CONNECTION_NAME = "paddle"


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _UpdateCustomerCompleted(dex.Step[MutationResult[PaddleCustomer]]):
    def get_step_type(self) -> str:
        return "PaddleUpdateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleCustomer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomerFlow(dex.Flow[UpdateCustomerInput]):
    """Update a Paddle customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomerCompleted()
        self._operation = new_update_customer_step(
            step_type="PaddleUpdateCustomer",
            step_input_type=UpdateCustomerInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Update a Paddle customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleUpdateCustomerPython"

    def get_steps(self) -> dex.StepList[UpdateCustomerInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ArchiveCustomerCompleted(dex.Step[MutationResult[PaddleCustomer]]):
    def get_step_type(self) -> str:
        return "PaddleArchiveCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleCustomer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ArchiveCustomerFlow(dex.Flow[CustomerIDInput]):
    """Archive a Paddle customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ArchiveCustomerCompleted()
        self._operation = new_archive_customer_step(
            step_type="PaddleArchiveCustomer",
            step_input_type=CustomerIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Archive a Paddle customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            archived=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleArchiveCustomerPython"

    def get_steps(self) -> dex.StepList[CustomerIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _UpdateDiscountCompleted(dex.Step[MutationResult[PaddleDiscount]]):
    def get_step_type(self) -> str:
        return "PaddleUpdateDiscountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleDiscount]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateDiscountFlow(dex.Flow[UpdateDiscountInput]):
    """Update a Paddle discount."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateDiscountCompleted()
        self._operation = new_update_discount_step(
            step_type="PaddleUpdateDiscount",
            step_input_type=UpdateDiscountInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Update a Paddle discount.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleUpdateDiscountPython"

    def get_steps(self) -> dex.StepList[UpdateDiscountInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ArchiveDiscountCompleted(dex.Step[MutationResult[PaddleDiscount]]):
    def get_step_type(self) -> str:
        return "PaddleArchiveDiscountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleDiscount]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ArchiveDiscountFlow(dex.Flow[DiscountIDInput]):
    """Archive a Paddle discount."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ArchiveDiscountCompleted()
        self._operation = new_archive_discount_step(
            step_type="PaddleArchiveDiscount",
            step_input_type=DiscountIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Archive a Paddle discount.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            archived=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleArchiveDiscountPython"

    def get_steps(self) -> dex.StepList[DiscountIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _UpdateProductCompleted(dex.Step[MutationResult[PaddleProduct]]):
    def get_step_type(self) -> str:
        return "PaddleUpdateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleProduct]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProductFlow(dex.Flow[UpdateProductInput]):
    """Update a Paddle product."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProductCompleted()
        self._operation = new_update_product_step(
            step_type="PaddleUpdateProduct",
            step_input_type=UpdateProductInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Update a Paddle product.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleUpdateProductPython"

    def get_steps(self) -> dex.StepList[UpdateProductInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ArchiveProductCompleted(dex.Step[MutationResult[PaddleProduct]]):
    def get_step_type(self) -> str:
        return "PaddleArchiveProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleProduct]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ArchiveProductFlow(dex.Flow[ProductIDInput]):
    """Archive a Paddle product."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ArchiveProductCompleted()
        self._operation = new_archive_product_step(
            step_type="PaddleArchiveProduct",
            step_input_type=ProductIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Archive a Paddle product.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            archived=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleArchiveProductPython"

    def get_steps(self) -> dex.StepList[ProductIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _UpdatePriceCompleted(dex.Step[MutationResult[PaddlePrice]]):
    def get_step_type(self) -> str:
        return "PaddleUpdatePriceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddlePrice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePriceFlow(dex.Flow[UpdatePriceInput]):
    """Update a Paddle price."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePriceCompleted()
        self._operation = new_update_price_step(
            step_type="PaddleUpdatePrice",
            step_input_type=UpdatePriceInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Update a Paddle price.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleUpdatePricePython"

    def get_steps(self) -> dex.StepList[UpdatePriceInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _ArchivePriceCompleted(dex.Step[MutationResult[PaddlePrice]]):
    def get_step_type(self) -> str:
        return "PaddleArchivePriceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddlePrice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ArchivePriceFlow(dex.Flow[PriceIDInput]):
    """Archive a Paddle price."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ArchivePriceCompleted()
        self._operation = new_archive_price_step(
            step_type="PaddleArchivePrice",
            step_input_type=PriceIDInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Archive a Paddle price.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            archived=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleArchivePricePython"

    def get_steps(self) -> dex.StepList[PriceIDInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _UpdateTransactionCompleted(dex.Step[MutationResult[TransactionStatus]]):
    def get_step_type(self) -> str:
        return "PaddleUpdateTransactionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransactionStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTransactionFlow(dex.Flow[UpdateTransactionInput]):
    """Update a Paddle transaction."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTransactionCompleted()
        self._operation = new_update_transaction_step(
            step_type="PaddleUpdateTransaction",
            step_input_type=UpdateTransactionInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Update a Paddle transaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleUpdateTransactionPython"

    def get_steps(self) -> dex.StepList[UpdateTransactionInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _CancelTransactionCompleted(dex.Step[MutationResult[TransactionStatus]]):
    def get_step_type(self) -> str:
        return "PaddleCancelTransactionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransactionStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelTransactionFlow(dex.Flow[GetTransactionInput]):
    """Cancel a Paddle transaction."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelTransactionCompleted()
        self._operation = new_cancel_transaction_step(
            step_type="PaddleCancelTransaction",
            step_input_type=GetTransactionInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Cancel a Paddle transaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            canceled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleCancelTransactionPython"

    def get_steps(self) -> dex.StepList[GetTransactionInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paddle group-label:"Paddle"
# dex:explanation text:"Return the successful result."
class _SetNextBillingDateCompleted(dex.Step[MutationResult[PaddleSubscription]]):
    def get_step_type(self) -> str:
        return "PaddleSetNextBillingDateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaddleSubscription]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetNextBillingDateFlow(dex.Flow[SetNextBillingDateInput]):
    """Change the next Paddle renewal without immediate billing."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetNextBillingDateCompleted()
        self._operation = new_set_next_billing_date_step(
            step_type="PaddleSetNextBillingDate",
            step_input_type=SetNextBillingDateInput,
            annotations={
                "groupId": "paddle",
                "groupLabel": "Paddle",
                "explanation": "Change the next Paddle renewal without immediate billing.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PaddleSetNextBillingDatePython"

    def get_steps(self) -> dex.StepList[SetNextBillingDateInput]:
        """Register the Paddle operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
