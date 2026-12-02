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

CONNECTOR_ID = "square"
PROVIDER = "square"
LIST_PAYMENTS_OPERATION_ID = "listPayments"
GET_PAYMENT_OPERATION_ID = "getPayment"
CREATE_PAYMENT_OPERATION_ID = "createPayment"
UPDATE_PAYMENT_OPERATION_ID = "updatePayment"
CANCEL_PAYMENT_OPERATION_ID = "cancelPayment"
COMPLETE_PAYMENT_OPERATION_ID = "completePayment"
LIST_REFUNDS_OPERATION_ID = "listRefunds"
GET_REFUND_OPERATION_ID = "getRefund"
REFUND_PAYMENT_OPERATION_ID = "refundPayment"
LIST_CUSTOMERS_OPERATION_ID = "listCustomers"
SEARCH_CUSTOMERS_OPERATION_ID = "searchCustomers"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
SEARCH_ORDERS_OPERATION_ID = "searchOrders"
GET_ORDER_OPERATION_ID = "getOrder"
LIST_CATALOG_OBJECTS_OPERATION_ID = "listCatalogObjects"
SEARCH_CATALOG_OBJECTS_OPERATION_ID = "searchCatalogObjects"
GET_CATALOG_OBJECT_OPERATION_ID = "getCatalogObject"
RETRIEVE_INVENTORY_COUNT_OPERATION_ID = "retrieveInventoryCount"
LIST_INVOICES_OPERATION_ID = "listInvoices"
GET_INVOICE_OPERATION_ID = "getInvoice"
LIST_LOCATIONS_OPERATION_ID = "listLocations"
GET_LOCATION_OPERATION_ID = "getLocation"
CANCELED = "canceled"
COMPLETED = "completed"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REFUNDED = "refunded"
UPDATED = "updated"

LIST_PAYMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PAYMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of Square payments.", False),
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

GET_PAYMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Read one Square payment.", False),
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

CREATE_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Square created the payment.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the payment.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Square updated the payment.", False),
        BranchDefinition(NOT_FOUND, "The payment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(CANCELED, "Square canceled the payment.", False),
        BranchDefinition(NOT_FOUND, "The payment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the cancellation.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

COMPLETE_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, COMPLETE_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(COMPLETED, "Square completed the payment.", False),
        BranchDefinition(NOT_FOUND, "The payment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the capture.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Square listed the refunds.", False),
        BranchDefinition(NOT_FOUND, "The requested refund resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Square returned the refund.", False),
        BranchDefinition(NOT_FOUND, "The refund was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

REFUND_PAYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REFUND_PAYMENT_OPERATION_ID),
    (
        BranchDefinition(REFUNDED, "Square accepted the refund.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the refund.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of Square customers.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Search Square customers by email or reference ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Read one Square customer.", False),
        BranchDefinition(NOT_FOUND, "The customer was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_ORDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_ORDERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Search one page of Square orders for a location.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Read one Square order.", False),
        BranchDefinition(NOT_FOUND, "The order was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CATALOG_OBJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CATALOG_OBJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of Square catalog items.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_CATALOG_OBJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_CATALOG_OBJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Search Square catalog items by text.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CATALOG_OBJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CATALOG_OBJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Read one Square catalog object.", False),
        BranchDefinition(NOT_FOUND, "The catalog object was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

RETRIEVE_INVENTORY_COUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, RETRIEVE_INVENTORY_COUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Read inventory counts for a catalog variation.", False),
        BranchDefinition(NOT_FOUND, "The catalog variation was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INVOICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INVOICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of invoices at a Square location.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INVOICE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INVOICE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Read one Square invoice.", False),
        BranchDefinition(NOT_FOUND, "The invoice was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LOCATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LOCATIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Square returned seller locations.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_LOCATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LOCATION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Square returned the seller location.", False),
        BranchDefinition(NOT_FOUND, "The location was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Square returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
