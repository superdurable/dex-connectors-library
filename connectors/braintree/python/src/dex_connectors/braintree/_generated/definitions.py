# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "braintree"
PROVIDER = "braintree"
GET_DISPUTE_OPERATION_ID = "getDispute"
SEARCH_DISPUTES_OPERATION_ID = "searchDisputes"
SEARCH_TRANSACTIONS_OPERATION_ID = "searchTransactions"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
GET_PAYMENT_METHOD_OPERATION_ID = "getPaymentMethod"
GET_REFUND_OPERATION_ID = "getRefund"
GET_TRANSACTION_OPERATION_ID = "getTransaction"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SEARCHED = "searched"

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
