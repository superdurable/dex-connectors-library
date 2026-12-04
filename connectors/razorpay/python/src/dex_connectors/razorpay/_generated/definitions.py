# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "razorpay"
PROVIDER = "razorpay"
GET_PAYMENT_OPERATION_ID = "getPayment"
LIST_PAYMENT_LINKS_OPERATION_ID = "listPaymentLinks"
GET_PAYMENT_LINK_OPERATION_ID = "getPaymentLink"
CREATE_PAYMENT_LINK_OPERATION_ID = "createPaymentLink"
CANCEL_PAYMENT_LINK_OPERATION_ID = "cancelPaymentLink"
LIST_REFUNDS_OPERATION_ID = "listRefunds"
GET_REFUND_OPERATION_ID = "getRefund"
CREATE_NORMAL_REFUND_OPERATION_ID = "createNormalRefund"
LIST_PAYMENTS_OPERATION_ID = "listPayments"
CAPTURE_PAYMENT_OPERATION_ID = "capturePayment"
LIST_ORDERS_OPERATION_ID = "listOrders"
GET_ORDER_OPERATION_ID = "getOrder"
CREATE_ORDER_OPERATION_ID = "createOrder"
CANCELLED = "cancelled"
CAPTURED = "captured"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

GET_PAYMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Razorpay returned the payment.", False),
        BranchDefinition(NOT_FOUND, "Razorpay did not expose the payment.", True),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PAYMENT_LINKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PAYMENT_LINKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Razorpay returned payment links.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned unusable link data.", True),
        BranchDefinition(DEFECT, "The credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PAYMENT_LINK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PAYMENT_LINK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Razorpay returned the payment link.", False),
        BranchDefinition(NOT_FOUND, "The payment link was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned unusable link data.", True),
        BranchDefinition(DEFECT, "The link ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_PAYMENT_LINK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PAYMENT_LINK_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Razorpay created or confirmed the payment link.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected link creation.", True),
        BranchDefinition(DEFECT, "Invalid amount or currency or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_PAYMENT_LINK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_PAYMENT_LINK_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "The link is cancelled.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected cancellation.", True),
        BranchDefinition(DEFECT, "Invalid link ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_REFUNDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_REFUNDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Razorpay returned a refund page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the refund list.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned unusable refund data.", True),
        BranchDefinition(DEFECT, "The page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_REFUND_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_REFUND_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Razorpay returned the refund.", False),
        BranchDefinition(NOT_FOUND, "The refund was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the refund lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned unusable refund data.", True),
        BranchDefinition(DEFECT, "The refund ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_NORMAL_REFUND_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_NORMAL_REFUND_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Razorpay accepted the normal refund.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the refund.", True),
        BranchDefinition(DEFECT, "The refund input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_PAYMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PAYMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Razorpay returned a payment page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the payment list.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned unusable payment data.", True),
        BranchDefinition(DEFECT, "The page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CAPTURE_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CAPTURE_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(CAPTURED, "The payment is captured for the requested amount.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected capture.", True),
        BranchDefinition(DEFECT, "The payment input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ORDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ORDERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Razorpay returned an order page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the order list.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned unusable order data.", True),
        BranchDefinition(DEFECT, "The page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ORDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ORDER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Razorpay returned the order.", False),
        BranchDefinition(NOT_FOUND, "The order was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected the order lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Razorpay returned unusable order data.", True),
        BranchDefinition(DEFECT, "The order ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ORDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ORDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Razorpay created or confirmed this order.", False),
        BranchDefinition(PROVIDER_REJECTED, "Razorpay conclusively rejected order creation.", True),
        BranchDefinition(DEFECT, "The order input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
