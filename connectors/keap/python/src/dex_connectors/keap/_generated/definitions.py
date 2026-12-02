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

CONNECTOR_ID = "keap"
PROVIDER = "keap"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
UPSERT_CONTACT_OPERATION_ID = "upsertContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
GET_COMPANY_OPERATION_ID = "getCompany"
LIST_COMPANIES_OPERATION_ID = "listCompanies"
UPDATE_COMPANY_OPERATION_ID = "updateCompany"
DELETE_COMPANY_OPERATION_ID = "deleteCompany"
GET_CONTACT_NOTE_OPERATION_ID = "getContactNote"
LIST_CONTACT_NOTES_OPERATION_ID = "listContactNotes"
UPDATE_CONTACT_NOTE_OPERATION_ID = "updateContactNote"
DELETE_CONTACT_NOTE_OPERATION_ID = "deleteContactNote"
LIST_CONTACT_TAGS_OPERATION_ID = "listContactTags"
APPLY_CONTACT_TAG_OPERATION_ID = "applyContactTag"
REMOVE_CONTACT_TAG_OPERATION_ID = "removeContactTag"
GET_ORDER_OPERATION_ID = "getOrder"
LIST_ORDERS_OPERATION_ID = "listOrders"
UPDATE_ORDER_TITLE_OPERATION_ID = "updateOrderTitle"
DELETE_ORDER_OPERATION_ID = "deleteOrder"
GET_PRODUCT_OPERATION_ID = "getProduct"
LIST_PRODUCTS_OPERATION_ID = "listProducts"
UPDATE_PRODUCT_OPERATION_ID = "updateProduct"
DELETE_PRODUCT_OPERATION_ID = "deleteProduct"
LIST_EMAILS_OPERATION_ID = "listEmails"
DELETE_EMAIL_RECORD_OPERATION_ID = "deleteEmailRecord"
LIST_FILES_OPERATION_ID = "listFiles"
DELETE_FILE_OPERATION_ID = "deleteFile"
APPLIED = "applied"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
UPDATED = "updated"
UPSERTED = "upserted"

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

UPSERT_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "Keap returned the created or updated contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Keap conclusively rejected the contact.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Keap accepted the deletion.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

UPDATE_COMPANY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_COMPANY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Keap updated the company.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the company.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_COMPANY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_COMPANY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Keap accepted the deletion.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the company.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

UPDATE_CONTACT_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_NOTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Keap updated the note.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTACT_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_NOTE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Keap accepted the note deletion.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

APPLY_CONTACT_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, APPLY_CONTACT_TAG_OPERATION_ID),
    (
        BranchDefinition(APPLIED, "Keap accepted the tag application.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the tag or contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the tag application.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_CONTACT_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_CONTACT_TAG_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Keap accepted the tag removal.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the tag or contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the tag removal.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

UPDATE_ORDER_TITLE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ORDER_TITLE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Keap updated the order.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the order.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Keap accepted the order deletion.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the order.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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

UPDATE_PRODUCT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Keap updated the product.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the product.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Keap accepted the product deletion.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the product.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

DELETE_EMAIL_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_EMAIL_RECORD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Keap accepted the record deletion.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the record.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

DELETE_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FILE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Keap accepted the file deletion.", False),
        BranchDefinition(NOT_FOUND, "Keap did not find the file.", True),
        BranchDefinition(PROVIDER_REJECTED, "Keap rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
