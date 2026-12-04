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

CONNECTOR_ID = "shopify"
PROVIDER = "shopify"
GET_ORDER_OPERATION_ID = "getOrder"
LIST_ORDERS_OPERATION_ID = "listOrders"
COUNT_ORDERS_OPERATION_ID = "countOrders"
CREATE_ORDER_OPERATION_ID = "createOrder"
UPDATE_ORDER_OPERATION_ID = "updateOrder"
DELETE_ORDER_OPERATION_ID = "deleteOrder"
GET_PRODUCT_OPERATION_ID = "getProduct"
LIST_PRODUCTS_OPERATION_ID = "listProducts"
CREATE_PRODUCT_OPERATION_ID = "createProduct"
UPDATE_PRODUCT_OPERATION_ID = "updateProduct"
DELETE_PRODUCT_OPERATION_ID = "deleteProduct"
COUNTED = "counted"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_ORDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ORDER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Read one Shopify order.", False),
        BranchDefinition(NOT_FOUND, "The requested resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ORDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ORDERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of Shopify orders.", False),
        BranchDefinition(NOT_FOUND, "The requested resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

COUNT_ORDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, COUNT_ORDERS_OPERATION_ID),
    (
        BranchDefinition(COUNTED, "Count matching Shopify orders.", False),
        BranchDefinition(NOT_FOUND, "The requested resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Shopify created the order.", False),
        BranchDefinition(PROVIDER_REJECTED, "Shopify conclusively rejected the order.", True),
        BranchDefinition(UNCERTAIN, "An order may have been created but could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ORDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ORDER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Shopify updated the order.", False),
        BranchDefinition(NOT_FOUND, "The order was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shopify rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Shopify returned invalid order JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ORDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ORDER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Shopify deleted the order.", False),
        BranchDefinition(NOT_FOUND, "The order was already absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shopify rejected deletion.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_PRODUCT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Shopify returned the product.", False),
        BranchDefinition(NOT_FOUND, "The product was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shopify rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Shopify returned invalid product JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Shopify returned one product page.", False),
        BranchDefinition(NOT_FOUND, "The product collection was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shopify rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Shopify returned invalid product JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Shopify created the product.", False),
        BranchDefinition(PROVIDER_REJECTED, "Shopify rejected creation.", True),
        BranchDefinition(UNCERTAIN, "A product may have been created but could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(UPDATED, "Shopify updated the product.", False),
        BranchDefinition(NOT_FOUND, "The product was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shopify rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Shopify returned invalid product JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PRODUCT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Shopify deleted the product.", False),
        BranchDefinition(NOT_FOUND, "The product was already absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shopify rejected deletion.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
