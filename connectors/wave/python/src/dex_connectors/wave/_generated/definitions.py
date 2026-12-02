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

CONNECTOR_ID = "wave"
PROVIDER = "wave"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
LIST_CUSTOMERS_OPERATION_ID = "listCustomers"
CREATE_CUSTOMER_OPERATION_ID = "createCustomer"
UPDATE_CUSTOMER_OPERATION_ID = "updateCustomer"
DELETE_CUSTOMER_OPERATION_ID = "deleteCustomer"
LIST_PRODUCTS_OPERATION_ID = "listProducts"
GET_PRODUCT_OPERATION_ID = "getProduct"
CREATE_PRODUCT_OPERATION_ID = "createProduct"
UPDATE_PRODUCT_OPERATION_ID = "updateProduct"
ARCHIVE_PRODUCT_OPERATION_ID = "archiveProduct"
LIST_INVOICES_OPERATION_ID = "listInvoices"
GET_INVOICE_OPERATION_ID = "getInvoice"
CREATE_INVOICE_OPERATION_ID = "createInvoice"
UPDATE_INVOICE_OPERATION_ID = "updateInvoice"
APPROVE_INVOICE_OPERATION_ID = "approveInvoice"
DELETE_INVOICE_OPERATION_ID = "deleteInvoice"
SEND_INVOICE_OPERATION_ID = "sendInvoice"
APPROVED = "approved"
ARCHIVED = "archived"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SENT = "sent"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_CUSTOMER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Wave returned the customer.", False),
        BranchDefinition(NOT_FOUND, "The business or customer was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wave conclusively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wave returned a page of customers.", False),
        BranchDefinition(NOT_FOUND, "The business was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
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
        BranchDefinition(CREATED, "Wave created the customer.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the customer input.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but could not be confirmed.", True),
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
        BranchDefinition(UPDATED, "Wave updated the customer.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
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
        BranchDefinition(DELETED, "Wave deleted the customer.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Wave returned a page of products.", False),
        BranchDefinition(NOT_FOUND, "The business was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Wave returned the product.", False),
        BranchDefinition(NOT_FOUND, "The business or product was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Wave created the product.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the product input.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but could not be confirmed.", True),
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

UPDATE_PRODUCT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Wave updated the product.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(ARCHIVED, "Wave archived the product.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the archive request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_INVOICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INVOICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wave returned a page of invoices.", False),
        BranchDefinition(NOT_FOUND, "The business was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Wave returned the invoice.", False),
        BranchDefinition(NOT_FOUND, "The business or invoice was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Wave created the invoice.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the invoice input.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but could not be confirmed.", True),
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

UPDATE_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INVOICE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Wave updated the invoice.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

APPROVE_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, APPROVE_INVOICE_OPERATION_ID),
    (
        BranchDefinition(APPROVED, "Wave approved the invoice.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected approval.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Wave deleted the invoice.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Wave returned malformed JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_INVOICE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Wave queued the invoice email.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wave rejected the send request.", True),
        BranchDefinition(UNCERTAIN, "The email may have been queued but could not be confirmed.", True),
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
