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

CONNECTOR_ID = "keap"
PROVIDER = "keap"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_COMPANY_OPERATION_ID = "getCompany"
LIST_COMPANIES_OPERATION_ID = "listCompanies"
GET_CONTACT_NOTE_OPERATION_ID = "getContactNote"
LIST_CONTACT_NOTES_OPERATION_ID = "listContactNotes"
LIST_CONTACT_TAGS_OPERATION_ID = "listContactTags"
GET_ORDER_OPERATION_ID = "getOrder"
LIST_ORDERS_OPERATION_ID = "listOrders"
GET_PRODUCT_OPERATION_ID = "getProduct"
LIST_PRODUCTS_OPERATION_ID = "listProducts"
LIST_EMAILS_OPERATION_ID = "listEmails"
LIST_FILES_OPERATION_ID = "listFiles"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Keap returned the contact.", False),
        BranchDefinition(NOT_FOUND, "Keap returned 404 for this contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Keap returned a contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Keap conclusively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_COMPANY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COMPANY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Keap returned the company.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the company.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid company JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_COMPANIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COMPANIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Keap returned a company page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid company list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_NOTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_NOTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Keap returned the note.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid note JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Keap returned a note page.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid note list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_TAGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_TAGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Keap returned a tag page.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid tag list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Keap returned the order.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the order.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid order JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Keap returned an order page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid order list JSON.", True),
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
        BranchDefinition(FOUND, "Keap returned the product.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the product.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid product JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Keap returned a product page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid product list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EMAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EMAILS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Keap returned an email page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid email list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_FILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FILES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Keap returned a file page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Keap returned invalid file list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
