# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Razorpay payment resource Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.razorpay import (
    CancelPaymentLinkInput,
    CapturePaymentInput,
    Connection,
    CreateNormalRefundInput,
    CreateOrderInput,
    CreatePaymentLinkInput,
    GetOrderInput,
    GetPaymentLinkInput,
    GetRefundInput,
    ListOrdersInput,
    ListPaymentLinksInput,
    ListPaymentsInput,
    ListRefundsInput,
    OrderPage,
    OrderSummary,
    PaymentLinkPage,
    PaymentLinkSummary,
    PaymentPage,
    PaymentStatus,
    RefundPage,
    RefundStatus,
    new_cancel_payment_link_step,
    new_capture_payment_step,
    new_create_normal_refund_step,
    new_create_order_step,
    new_create_payment_link_step,
    new_get_order_step,
    new_get_payment_link_step,
    new_get_refund_step,
    new_list_orders_step,
    new_list_payment_links_step,
    new_list_payments_step,
    new_list_refunds_step,
)

CONNECTION_NAME = "razorpay"


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the listed result."
class _ListPaymentLinksCompleted(dex.Step[QueryResult[PaymentLinkPage]]):
    def get_step_type(self) -> str:
        return "RazorpayListPaymentLinksCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaymentLinkPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPaymentLinksFlow(dex.Flow[ListPaymentLinksInput]):
    """List standard payment links."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPaymentLinksCompleted()
        self._operation = new_list_payment_links_step(
            step_type="RazorpayListPaymentLinks",
            step_input_type=ListPaymentLinksInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "List standard payment links.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayListPaymentLinksPython"

    def get_steps(self) -> dex.StepList[ListPaymentLinksInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the found result."
class _GetPaymentLinkCompleted(dex.Step[QueryResult[PaymentLinkSummary]]):
    def get_step_type(self) -> str:
        return "RazorpayGetPaymentLinkCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaymentLinkSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPaymentLinkFlow(dex.Flow[GetPaymentLinkInput]):
    """Read one standard payment link."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPaymentLinkCompleted()
        self._operation = new_get_payment_link_step(
            step_type="RazorpayGetPaymentLink",
            step_input_type=GetPaymentLinkInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Read one standard payment link.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayGetPaymentLinkPython"

    def get_steps(self) -> dex.StepList[GetPaymentLinkInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the created result."
class _CreatePaymentLinkCompleted(dex.Step[MutationResult[PaymentLinkSummary]]):
    def get_step_type(self) -> str:
        return "RazorpayCreatePaymentLinkCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentLinkSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePaymentLinkFlow(dex.Flow[CreatePaymentLinkInput]):
    """Create a standard payment link without notifications."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePaymentLinkCompleted()
        self._operation = new_create_payment_link_step(
            step_type="RazorpayCreatePaymentLink",
            step_input_type=CreatePaymentLinkInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Create a standard payment link without notifications.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayCreatePaymentLinkPython"

    def get_steps(self) -> dex.StepList[CreatePaymentLinkInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the cancelled result."
class _CancelPaymentLinkCompleted(dex.Step[MutationResult[PaymentLinkSummary]]):
    def get_step_type(self) -> str:
        return "RazorpayCancelPaymentLinkCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentLinkSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelPaymentLinkFlow(dex.Flow[CancelPaymentLinkInput]):
    """Cancel one standard payment link."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelPaymentLinkCompleted()
        self._operation = new_cancel_payment_link_step(
            step_type="RazorpayCancelPaymentLink",
            step_input_type=CancelPaymentLinkInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Cancel one standard payment link.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            cancelled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayCancelPaymentLinkPython"

    def get_steps(self) -> dex.StepList[CancelPaymentLinkInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the listed result."
class _ListRefundsCompleted(dex.Step[QueryResult[RefundPage]]):
    def get_step_type(self) -> str:
        return "RazorpayListRefundsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RefundPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRefundsFlow(dex.Flow[ListRefundsInput]):
    """List a page of refunds."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRefundsCompleted()
        self._operation = new_list_refunds_step(
            step_type="RazorpayListRefunds",
            step_input_type=ListRefundsInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "List a page of refunds.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayListRefundsPython"

    def get_steps(self) -> dex.StepList[ListRefundsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the found result."
class _GetRefundCompleted(dex.Step[QueryResult[RefundStatus]]):
    def get_step_type(self) -> str:
        return "RazorpayGetRefundCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RefundStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRefundFlow(dex.Flow[GetRefundInput]):
    """Read one refund."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRefundCompleted()
        self._operation = new_get_refund_step(
            step_type="RazorpayGetRefund",
            step_input_type=GetRefundInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Read one refund.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayGetRefundPython"

    def get_steps(self) -> dex.StepList[GetRefundInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the created result."
class _CreateNormalRefundCompleted(dex.Step[MutationResult[RefundStatus]]):
    def get_step_type(self) -> str:
        return "RazorpayCreateNormalRefundCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RefundStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateNormalRefundFlow(dex.Flow[CreateNormalRefundInput]):
    """Create an idempotent normal refund."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateNormalRefundCompleted()
        self._operation = new_create_normal_refund_step(
            step_type="RazorpayCreateNormalRefund",
            step_input_type=CreateNormalRefundInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Create an idempotent normal refund.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayCreateNormalRefundPython"

    def get_steps(self) -> dex.StepList[CreateNormalRefundInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the listed result."
class _ListPaymentsCompleted(dex.Step[QueryResult[PaymentPage]]):
    def get_step_type(self) -> str:
        return "RazorpayListPaymentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaymentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPaymentsFlow(dex.Flow[ListPaymentsInput]):
    """List a page of payments."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPaymentsCompleted()
        self._operation = new_list_payments_step(
            step_type="RazorpayListPayments",
            step_input_type=ListPaymentsInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "List a page of payments.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayListPaymentsPython"

    def get_steps(self) -> dex.StepList[ListPaymentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the captured result."
class _CapturePaymentCompleted(dex.Step[MutationResult[PaymentStatus]]):
    def get_step_type(self) -> str:
        return "RazorpayCapturePaymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CapturePaymentFlow(dex.Flow[CapturePaymentInput]):
    """Capture a payment for its authorized amount."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CapturePaymentCompleted()
        self._operation = new_capture_payment_step(
            step_type="RazorpayCapturePayment",
            step_input_type=CapturePaymentInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Capture a payment for its authorized amount.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            captured=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayCapturePaymentPython"

    def get_steps(self) -> dex.StepList[CapturePaymentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the listed result."
class _ListOrdersCompleted(dex.Step[QueryResult[OrderPage]]):
    def get_step_type(self) -> str:
        return "RazorpayListOrdersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrderPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrdersFlow(dex.Flow[ListOrdersInput]):
    """List a page of orders."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrdersCompleted()
        self._operation = new_list_orders_step(
            step_type="RazorpayListOrders",
            step_input_type=ListOrdersInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "List a page of orders.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayListOrdersPython"

    def get_steps(self) -> dex.StepList[ListOrdersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the found result."
class _GetOrderCompleted(dex.Step[QueryResult[OrderSummary]]):
    def get_step_type(self) -> str:
        return "RazorpayGetOrderCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrderSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrderFlow(dex.Flow[GetOrderInput]):
    """Read one order."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrderCompleted()
        self._operation = new_get_order_step(
            step_type="RazorpayGetOrder",
            step_input_type=GetOrderInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Read one order.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayGetOrderPython"

    def get_steps(self) -> dex.StepList[GetOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:razorpay group-label:"Razorpay"
# dex:explanation text:"Return the created result."
class _CreateOrderCompleted(dex.Step[MutationResult[OrderSummary]]):
    def get_step_type(self) -> str:
        return "RazorpayCreateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OrderSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOrderFlow(dex.Flow[CreateOrderInput]):
    """Create or recover an order by receipt."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOrderCompleted()
        self._operation = new_create_order_step(
            step_type="RazorpayCreateOrder",
            step_input_type=CreateOrderInput,
            annotations={
                "groupId": "razorpay",
                "groupLabel": "Razorpay",
                "explanation": "Create or recover an order by receipt.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RazorpayCreateOrderPython"

    def get_steps(self) -> dex.StepList[CreateOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
