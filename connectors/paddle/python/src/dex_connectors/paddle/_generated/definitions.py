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

CONNECTOR_ID = "paddle"
PROVIDER = "paddle"
LIST_CUSTOMERS_OPERATION_ID = "listCustomers"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
CREATE_CUSTOMER_OPERATION_ID = "createCustomer"
UPDATE_CUSTOMER_OPERATION_ID = "updateCustomer"
ARCHIVE_CUSTOMER_OPERATION_ID = "archiveCustomer"
LIST_DISCOUNTS_OPERATION_ID = "listDiscounts"
GET_DISCOUNT_OPERATION_ID = "getDiscount"
CREATE_DISCOUNT_OPERATION_ID = "createDiscount"
UPDATE_DISCOUNT_OPERATION_ID = "updateDiscount"
ARCHIVE_DISCOUNT_OPERATION_ID = "archiveDiscount"
LIST_PRODUCTS_OPERATION_ID = "listProducts"
GET_PRODUCT_OPERATION_ID = "getProduct"
CREATE_PRODUCT_OPERATION_ID = "createProduct"
UPDATE_PRODUCT_OPERATION_ID = "updateProduct"
ARCHIVE_PRODUCT_OPERATION_ID = "archiveProduct"
LIST_PRICES_OPERATION_ID = "listPrices"
GET_PRICE_OPERATION_ID = "getPrice"
CREATE_PRICE_OPERATION_ID = "createPrice"
UPDATE_PRICE_OPERATION_ID = "updatePrice"
ARCHIVE_PRICE_OPERATION_ID = "archivePrice"
LIST_TRANSACTIONS_OPERATION_ID = "listTransactions"
CREATE_TRANSACTION_OPERATION_ID = "createTransaction"
UPDATE_TRANSACTION_OPERATION_ID = "updateTransaction"
CANCEL_TRANSACTION_OPERATION_ID = "cancelTransaction"
LIST_SUBSCRIPTIONS_OPERATION_ID = "listSubscriptions"
GET_SUBSCRIPTION_OPERATION_ID = "getSubscription"
SET_NEXT_BILLING_DATE_OPERATION_ID = "setNextBillingDate"
GET_TRANSACTION_OPERATION_ID = "getTransaction"
ARCHIVED = "archived"
CANCELED = "canceled"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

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

CREATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Paddle created the customer.", False),
        BranchDefinition(UNCERTAIN, "Customer creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected creation.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Paddle updated the customer.", False),
        BranchDefinition(NOT_FOUND, "Customer is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed customer JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ARCHIVE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ARCHIVE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(ARCHIVED, "Paddle archived the customer.", False),
        BranchDefinition(NOT_FOUND, "Customer is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected archival.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed customer JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_DISCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DISCOUNT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Paddle returned the createDiscount.", False),
        BranchDefinition(UNCERTAIN, "Discount creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_DISCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DISCOUNT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Paddle returned the updateDiscount.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ARCHIVE_DISCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ARCHIVE_DISCOUNT_OPERATION_ID),
    (
        BranchDefinition(ARCHIVED, "Paddle returned the archiveDiscount.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_PRODUCT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Paddle returned the createProduct.", False),
        BranchDefinition(UNCERTAIN, "Product creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_PRODUCT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Paddle returned the updateProduct.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ARCHIVE_PRODUCT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ARCHIVE_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(ARCHIVED, "Paddle returned the archiveProduct.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_PRICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PRICE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Paddle returned the createPrice.", False),
        BranchDefinition(UNCERTAIN, "Price creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_PRICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PRICE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Paddle returned the updatePrice.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ARCHIVE_PRICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ARCHIVE_PRICE_OPERATION_ID),
    (
        BranchDefinition(ARCHIVED, "Paddle returned the archivePrice.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Paddle returned the createTransaction.", False),
        BranchDefinition(UNCERTAIN, "Draft transaction creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "providerRejected outcome.", True),
        BranchDefinition(DEFECT, "defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Paddle returned the updateTransaction.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(CANCELED, "Paddle returned the cancelTransaction.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

SET_NEXT_BILLING_DATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_NEXT_BILLING_DATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Paddle moved the next renewal.", False),
        BranchDefinition(NOT_FOUND, "Paddle did not find the subscription.", True),
        BranchDefinition(PROVIDER_REJECTED, "Paddle rejected the date change.", True),
        BranchDefinition(INVALID_RESPONSE, "Paddle returned malformed data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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
