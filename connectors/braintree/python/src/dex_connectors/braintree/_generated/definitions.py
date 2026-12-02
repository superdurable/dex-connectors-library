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

CONNECTOR_ID = "braintree"
PROVIDER = "braintree"
GET_DISPUTE_OPERATION_ID = "getDispute"
SEARCH_DISPUTES_OPERATION_ID = "searchDisputes"
DELETE_DISPUTE_EVIDENCE_OPERATION_ID = "deleteDisputeEvidence"
SEARCH_TRANSACTIONS_OPERATION_ID = "searchTransactions"
CHARGE_PAYMENT_METHOD_OPERATION_ID = "chargePaymentMethod"
CAPTURE_TRANSACTION_OPERATION_ID = "captureTransaction"
VOID_TRANSACTION_OPERATION_ID = "voidTransaction"
REFUND_TRANSACTION_OPERATION_ID = "refundTransaction"
DELETE_PAYMENT_METHOD_FROM_VAULT_OPERATION_ID = "deletePaymentMethodFromVault"
UPDATE_CUSTOMER_OPERATION_ID = "updateCustomer"
DELETE_CUSTOMER_OPERATION_ID = "deleteCustomer"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
GET_PAYMENT_METHOD_OPERATION_ID = "getPaymentMethod"
GET_REFUND_OPERATION_ID = "getRefund"
GET_TRANSACTION_OPERATION_ID = "getTransaction"
CAPTURED = "captured"
CHARGED = "charged"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REFUNDED = "refunded"
SEARCHED = "searched"
UPDATED = "updated"
VOIDED = "voided"

GET_DISPUTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DISPUTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid dispute JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_DISPUTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_DISPUTES_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid dispute JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_DISPUTE_EVIDENCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DISPUTE_EVIDENCE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid dispute JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEARCH_TRANSACTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_TRANSACTIONS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid search JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CHARGE_PAYMENT_METHOD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CHARGE_PAYMENT_METHOD_OPERATION_ID),
    (
        BranchDefinition(CHARGED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CAPTURE_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CAPTURE_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(CAPTURED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

VOID_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, VOID_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(VOIDED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REFUND_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REFUND_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(REFUNDED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PAYMENT_METHOD_FROM_VAULT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PAYMENT_METHOD_FROM_VAULT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The vaulted payment method was deleted.", False),
        BranchDefinition(NOT_FOUND, "The payment method was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed deletion JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Braintree updated the customer.", False),
        BranchDefinition(NOT_FOUND, "The customer was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed customer JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Braintree deleted the customer.", False),
        BranchDefinition(NOT_FOUND, "The customer was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree rejected deletion because payment methods may remain.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed deletion JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CUSTOMER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the customer.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or has another type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PAYMENT_METHOD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PAYMENT_METHOD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the payment method.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or has another type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Braintree returned the refund.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or has another type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TRANSACTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the transaction.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or is another object type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree returned a definite GraphQL or HTTP rejection.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
