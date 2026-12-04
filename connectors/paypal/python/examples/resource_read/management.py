# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable PayPal payout Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.paypal import (
    CancelPayoutItemInput,
    Connection,
    CreatePayoutBatchInput,
    GetPayoutBatchInput,
    GetPayoutItemInput,
    PayoutBatch,
    PayoutItem,
    new_cancel_payout_item_step,
    new_create_payout_batch_step,
    new_get_payout_batch_step,
    new_get_payout_item_step,
)

CONNECTION_NAME = "paypal"


# dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
# dex:explanation text:"Return the found result."
class _GetPayoutBatchCompleted(dex.Step[QueryResult[PayoutBatch]]):
    def execute(self, context: dex.Context, input: QueryResult[PayoutBatch]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPayoutBatchFlow(dex.Flow[GetPayoutBatchInput]):
    """Read a payout batch and one page of items."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPayoutBatchCompleted()
        self._operation = new_get_payout_batch_step(
            step_type="PayPalGetPayoutBatch",
            step_input_type=GetPayoutBatchInput,
            annotations={
                "groupId": "paypal-payouts",
                "groupLabel": "PayPal Payouts",
                "explanation": "Read a payout batch and one page of items.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PayPalGetPayoutBatchPython"

    def get_steps(self) -> dex.StepList[GetPayoutBatchInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
# dex:explanation text:"Return the found result."
class _GetPayoutItemCompleted(dex.Step[QueryResult[PayoutItem]]):
    def execute(self, context: dex.Context, input: QueryResult[PayoutItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPayoutItemFlow(dex.Flow[GetPayoutItemInput]):
    """Read the status of one payout item by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPayoutItemCompleted()
        self._operation = new_get_payout_item_step(
            step_type="PayPalGetPayoutItem",
            step_input_type=GetPayoutItemInput,
            annotations={
                "groupId": "paypal-payouts",
                "groupLabel": "PayPal Payouts",
                "explanation": "Read the status of one payout item by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PayPalGetPayoutItemPython"

    def get_steps(self) -> dex.StepList[GetPayoutItemInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
# dex:explanation text:"Return the created result."
class _CreatePayoutBatchCompleted(dex.Step[MutationResult[PayoutBatch]]):
    def execute(self, context: dex.Context, input: MutationResult[PayoutBatch]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePayoutBatchFlow(dex.Flow[CreatePayoutBatchInput]):
    """Create a payout batch with the stable sender batch ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePayoutBatchCompleted()
        self._operation = new_create_payout_batch_step(
            step_type="PayPalCreatePayoutBatch",
            step_input_type=CreatePayoutBatchInput,
            annotations={
                "groupId": "paypal-payouts",
                "groupLabel": "PayPal Payouts",
                "explanation": "Create a payout batch with the stable sender batch ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PayPalCreatePayoutBatchPython"

    def get_steps(self) -> dex.StepList[CreatePayoutBatchInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
# dex:explanation text:"Return the canceled result."
class _CancelPayoutItemCompleted(dex.Step[MutationResult[PayoutItem]]):
    def execute(self, context: dex.Context, input: MutationResult[PayoutItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelPayoutItemFlow(dex.Flow[CancelPayoutItemInput]):
    """Cancel the specified unclaimed payout item."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelPayoutItemCompleted()
        self._operation = new_cancel_payout_item_step(
            step_type="PayPalCancelPayoutItem",
            step_input_type=CancelPayoutItemInput,
            annotations={
                "groupId": "paypal-payouts",
                "groupLabel": "PayPal Payouts",
                "explanation": "Cancel the specified unclaimed payout item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            canceled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PayPalCancelPayoutItemPython"

    def get_steps(self) -> dex.StepList[CancelPayoutItemInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
