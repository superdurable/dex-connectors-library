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
CREATE_CUSTOMER_OPERATION_ID = "createCustomer"
UPDATE_CUSTOMER_OPERATION_ID = "updateCustomer"
DELETE_CUSTOMER_OPERATION_ID = "deleteCustomer"
SEARCH_ORDERS_OPERATION_ID = "searchOrders"
GET_ORDER_OPERATION_ID = "getOrder"
CREATE_ORDER_OPERATION_ID = "createOrder"
UPDATE_ORDER_OPERATION_ID = "updateOrder"
LIST_CATALOG_OBJECTS_OPERATION_ID = "listCatalogObjects"
SEARCH_CATALOG_OBJECTS_OPERATION_ID = "searchCatalogObjects"
GET_CATALOG_OBJECT_OPERATION_ID = "getCatalogObject"
UPSERT_CATALOG_OBJECT_OPERATION_ID = "upsertCatalogObject"
DELETE_CATALOG_OBJECT_OPERATION_ID = "deleteCatalogObject"
RETRIEVE_INVENTORY_COUNT_OPERATION_ID = "retrieveInventoryCount"
LIST_INVOICES_OPERATION_ID = "listInvoices"
GET_INVOICE_OPERATION_ID = "getInvoice"
CREATE_INVOICE_OPERATION_ID = "createInvoice"
UPDATE_INVOICE_OPERATION_ID = "updateInvoice"
PUBLISH_INVOICE_OPERATION_ID = "publishInvoice"
CANCEL_INVOICE_OPERATION_ID = "cancelInvoice"
DELETE_INVOICE_OPERATION_ID = "deleteInvoice"
SET_INVENTORY_PHYSICAL_COUNT_OPERATION_ID = "setInventoryPhysicalCount"
LIST_LOCATIONS_OPERATION_ID = "listLocations"
GET_LOCATION_OPERATION_ID = "getLocation"
CANCELED = "canceled"
COMPLETED = "completed"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
PUBLISHED = "published"
RECONCILED = "reconciled"
REFUNDED = "refunded"
UPDATED = "updated"
UPSERTED = "upserted"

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
        BranchDefinition(CANCELED, "The payment is CANCELED, whether this call or an earlier change voided it.", False),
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
        BranchDefinition(COMPLETED, "The payment is COMPLETED, whether this call or an earlier change captured it.", False),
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

CREATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Create a Square customer with a stable idempotency key.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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

UPDATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Update a Square customer profile with absolute field values.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Delete a Square customer profile.", False),
        BranchDefinition(NOT_FOUND, "The customer was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_ORDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ORDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Create a Square order with a stable idempotency key.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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

UPDATE_ORDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ORDER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Update an open Square order using its current version and a stable idempotency key.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

UPSERT_CATALOG_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_CATALOG_OBJECT_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "Create or fully replace one Square catalog item with a stable idempotency key.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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

DELETE_CATALOG_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CATALOG_OBJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Delete one Square catalog item and its dependent variations.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INVOICE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Create a draft email invoice for an open order.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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

UPDATE_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INVOICE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Update the description of a Square invoice by version.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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

PUBLISH_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_INVOICE_OPERATION_ID),
    (
        BranchDefinition(PUBLISHED, "Square published the invoice.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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

CANCEL_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_INVOICE_OPERATION_ID),
    (
        BranchDefinition(CANCELED, "Square canceled the invoice.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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

DELETE_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INVOICE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Square deleted the invoice.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_INVENTORY_PHYSICAL_COUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_INVENTORY_PHYSICAL_COUNT_OPERATION_ID),
    (
        BranchDefinition(RECONCILED, "Square reconciled the physical count.", False),
        BranchDefinition(PROVIDER_REJECTED, "Square conclusively rejected the request.", True),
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
