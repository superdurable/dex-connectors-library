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

CONNECTOR_ID = "adyen"
PROVIDER = "adyen"
GET_PAYMENT_LINK_OPERATION_ID = "getPaymentLink"
LOOKUP_CARD_BRANDS_BY_BIN_OPERATION_ID = "lookupCardBrandsByBIN"
CAPTURE_PAYMENT_OPERATION_ID = "capturePayment"
CANCEL_PAYMENT_OPERATION_ID = "cancelPayment"
REFUND_PAYMENT_OPERATION_ID = "refundPayment"
REVERSE_PAYMENT_OPERATION_ID = "reversePayment"
UPDATE_AUTHORISED_AMOUNT_OPERATION_ID = "updateAuthorisedAmount"
LIST_PAYMENT_METHODS_OPERATION_ID = "listPaymentMethods"
CREATE_PAYMENT_LINK_OPERATION_ID = "createPaymentLink"
EXPIRE_PAYMENT_LINK_OPERATION_ID = "expirePaymentLink"
CREATED = "created"
DEFECT = "defect"
EXPIRED = "expired"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
RECEIVED = "received"

GET_PAYMENT_LINK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PAYMENT_LINK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Adyen returned the payment link.", False),
        BranchDefinition(NOT_FOUND, "Adyen did not expose the payment link.", True),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Adyen returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LOOKUP_CARD_BRANDS_BY_BIN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LOOKUP_CARD_BRANDS_BY_BIN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Adyen returned card brands for the issuer BIN.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Adyen returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(RECEIVED, "Adyen received the modification for asynchronous processing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the modification.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(RECEIVED, "Adyen received the modification for asynchronous processing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the modification.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REFUND_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REFUND_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(RECEIVED, "Adyen received the modification for asynchronous processing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the modification.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REVERSE_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REVERSE_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(RECEIVED, "Adyen received the modification for asynchronous processing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the modification.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_AUTHORISED_AMOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_AUTHORISED_AMOUNT_OPERATION_ID),
    (
        BranchDefinition(RECEIVED, "Adyen received the modification for asynchronous processing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the modification.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_PAYMENT_METHODS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PAYMENT_METHODS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Adyen returned available payment methods.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Adyen returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Adyen created a payment link.", False),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected the payment link request.", True),
        BranchDefinition(INVALID_RESPONSE, "Adyen returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

EXPIRE_PAYMENT_LINK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, EXPIRE_PAYMENT_LINK_OPERATION_ID),
    (
        BranchDefinition(EXPIRED, "Adyen confirmed the link expired.", False),
        BranchDefinition(NOT_FOUND, "Adyen did not expose the payment link.", True),
        BranchDefinition(PROVIDER_REJECTED, "Adyen conclusively rejected expiry.", True),
        BranchDefinition(INVALID_RESPONSE, "Adyen returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
