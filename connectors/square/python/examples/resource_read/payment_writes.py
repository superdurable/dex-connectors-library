# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Square payment and refund writes."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.square import (
    CancelPaymentInput,
    CompletePaymentInput,
    Connection,
    CreatePaymentInput,
    Payment,
    Refund,
    RefundPaymentInput,
    UpdatePaymentInput,
    new_cancel_payment_step,
    new_complete_payment_step,
    new_create_payment_step,
    new_refund_payment_step,
    new_update_payment_step,
)

CONNECTION_NAME = "square"


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _CreatePaymentCompleted(dex.Step[MutationResult[Payment]]):
    def get_step_type(self) -> str:
        return "SquareCreatePaymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Payment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePaymentFlow(dex.Flow[CreatePaymentInput]):
    """Record a cash or external Square payment using a stable idempotency key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePaymentCompleted()
        self._operation = new_create_payment_step(
            step_type="SquareCreatePayment",
            step_input_type=CreatePaymentInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Record a cash or external Square payment using a stable idempotency key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareCreatePaymentPython"

    def get_steps(self) -> dex.StepList[CreatePaymentInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _UpdatePaymentCompleted(dex.Step[MutationResult[Payment]]):
    def get_step_type(self) -> str:
        return "SquareUpdatePaymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Payment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePaymentFlow(dex.Flow[UpdatePaymentInput]):
    """Update an approved Square payment amount with a stable idempotency key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePaymentCompleted()
        self._operation = new_update_payment_step(
            step_type="SquareUpdatePayment",
            step_input_type=UpdatePaymentInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Update an approved Square payment amount with a stable idempotency key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareUpdatePaymentPython"

    def get_steps(self) -> dex.StepList[UpdatePaymentInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _CancelPaymentCompleted(dex.Step[MutationResult[Payment]]):
    def get_step_type(self) -> str:
        return "SquareCancelPaymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Payment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelPaymentFlow(dex.Flow[CancelPaymentInput]):
    """Void an approved Square payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelPaymentCompleted()
        self._operation = new_cancel_payment_step(
            step_type="SquareCancelPayment",
            step_input_type=CancelPaymentInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Void an approved Square payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            canceled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareCancelPaymentPython"

    def get_steps(self) -> dex.StepList[CancelPaymentInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _CompletePaymentCompleted(dex.Step[MutationResult[Payment]]):
    def get_step_type(self) -> str:
        return "SquareCompletePaymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Payment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CompletePaymentFlow(dex.Flow[CompletePaymentInput]):
    """Capture an approved Square payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CompletePaymentCompleted()
        self._operation = new_complete_payment_step(
            step_type="SquareCompletePayment",
            step_input_type=CompletePaymentInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Capture an approved Square payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            completed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareCompletePaymentPython"

    def get_steps(self) -> dex.StepList[CompletePaymentInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _RefundPaymentCompleted(dex.Step[MutationResult[Refund]]):
    def get_step_type(self) -> str:
        return "SquareRefundPaymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Refund]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RefundPaymentFlow(dex.Flow[RefundPaymentInput]):
    """Refund part or all of a completed Square payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RefundPaymentCompleted()
        self._operation = new_refund_payment_step(
            step_type="SquareRefundPayment",
            step_input_type=RefundPaymentInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Refund part or all of a completed Square payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            refunded=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareRefundPaymentPython"

    def get_steps(self) -> dex.StepList[RefundPaymentInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
