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

CONNECTOR_ID = "paddle"
PROVIDER = "paddle"
LIST_CUSTOMERS_OPERATION_ID = "listCustomers"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
LIST_DISCOUNTS_OPERATION_ID = "listDiscounts"
GET_DISCOUNT_OPERATION_ID = "getDiscount"
LIST_PRODUCTS_OPERATION_ID = "listProducts"
GET_PRODUCT_OPERATION_ID = "getProduct"
LIST_PRICES_OPERATION_ID = "listPrices"
GET_PRICE_OPERATION_ID = "getPrice"
LIST_TRANSACTIONS_OPERATION_ID = "listTransactions"
LIST_SUBSCRIPTIONS_OPERATION_ID = "listSubscriptions"
GET_SUBSCRIPTION_OPERATION_ID = "getSubscription"
GET_TRANSACTION_OPERATION_ID = "getTransaction"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Paddle returned a customer page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed customer JSON.", True),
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
        BranchDefinition(FOUND, "Paddle returned the customer.", False),
        BranchDefinition(NOT_FOUND, "Customer is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed customer JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DISCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DISCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Paddle returned the listDiscounts.", False),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DISCOUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DISCOUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Paddle returned the getDiscount.", False),
        BranchDefinition(NOT_FOUND, "notFound outcome.", True),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PRODUCTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PRODUCTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Paddle returned the listProducts.", False),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PRODUCT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Paddle returned the getProduct.", False),
        BranchDefinition(NOT_FOUND, "notFound outcome.", True),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PRICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PRICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Paddle returned the listPrices.", False),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PRICE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PRICE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Paddle returned the getPrice.", False),
        BranchDefinition(NOT_FOUND, "notFound outcome.", True),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TRANSACTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TRANSACTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Paddle returned the listTransactions.", False),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBSCRIPTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIPTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Paddle returned subscriptions.", False),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBSCRIPTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Paddle returned the subscription.", False),
        BranchDefinition(NOT_FOUND, "Paddle did not find the subscription.", True),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed data.", True),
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
        BranchDefinition(FOUND, "Paddle returned the transaction.", False),
        BranchDefinition(NOT_FOUND, "Paddle did not expose the transaction.", True),
        BranchDefinition(PROVIDER_REJECTED, "Paddle conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
