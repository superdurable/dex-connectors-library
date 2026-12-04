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

CONNECTOR_ID = "freshsales"
PROVIDER = "freshsales"
LIST_CONTACT_VIEWS_OPERATION_ID = "listContactViews"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
CREATE_CONTACT_OPERATION_ID = "createContact"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
LIST_ACCOUNT_VIEWS_OPERATION_ID = "listAccountViews"
GET_ACCOUNT_OPERATION_ID = "getAccount"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
CREATE_ACCOUNT_OPERATION_ID = "createAccount"
UPDATE_ACCOUNT_OPERATION_ID = "updateAccount"
DELETE_ACCOUNT_OPERATION_ID = "deleteAccount"
LIST_DEAL_VIEWS_OPERATION_ID = "listDealViews"
GET_DEAL_OPERATION_ID = "getDeal"
LIST_DEALS_OPERATION_ID = "listDeals"
CREATE_DEAL_OPERATION_ID = "createDeal"
UPDATE_DEAL_OPERATION_ID = "updateDeal"
DELETE_DEAL_OPERATION_ID = "deleteDeal"
CREATE_NOTE_OPERATION_ID = "createNote"
UPDATE_NOTE_OPERATION_ID = "updateNote"
DELETE_NOTE_OPERATION_ID = "deleteNote"
GET_APPOINTMENT_OPERATION_ID = "getAppointment"
LIST_APPOINTMENTS_OPERATION_ID = "listAppointments"
CREATE_APPOINTMENT_OPERATION_ID = "createAppointment"
UPDATE_APPOINTMENT_OPERATION_ID = "updateAppointment"
DELETE_APPOINTMENT_OPERATION_ID = "deleteAppointment"
GET_SALES_ACTIVITY_OPERATION_ID = "getSalesActivity"
LIST_SALES_ACTIVITIES_OPERATION_ID = "listSalesActivities"
CREATE_SALES_ACTIVITY_OPERATION_ID = "createSalesActivity"
UPDATE_SALES_ACTIVITY_OPERATION_ID = "updateSalesActivity"
DELETE_SALES_ACTIVITY_OPERATION_ID = "deleteSalesActivity"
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

LIST_CONTACT_VIEWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_VIEWS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Freshsales returned the available contact views.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Unavailable or invalid connection credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Freshsales returned the selected contact.", False),
        BranchDefinition(NOT_FOUND, "No contact matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid contact ID or unavailable credentials.", True),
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
        BranchDefinition(LISTED, "Freshsales returned the contact page.", False),
        BranchDefinition(NOT_FOUND, "The contact view is unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Freshsales confirmed the new contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales conclusively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "A prior create may have succeeded without a confirmed contact ID.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Freshsales confirmed the requested names.", False),
        BranchDefinition(NOT_FOUND, "The contact is unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(DELETED, "The contact is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales conclusively rejected the deletion.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ACCOUNT_VIEWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNT_VIEWS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Freshsales confirmed the listAccountViews outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ACCOUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Freshsales confirmed the getAccount outcome.", False),
        BranchDefinition(NOT_FOUND, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Freshsales confirmed the listAccounts outcome.", False),
        BranchDefinition(NOT_FOUND, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Freshsales confirmed the createAccount outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(UNCERTAIN, "The create may have succeeded without a confirmed ID.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Freshsales confirmed the updateAccount outcome.", False),
        BranchDefinition(NOT_FOUND, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Freshsales confirmed the deleteAccount outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_DEAL_VIEWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DEAL_VIEWS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Freshsales confirmed the listDealViews outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DEAL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DEAL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Freshsales confirmed the getDeal outcome.", False),
        BranchDefinition(NOT_FOUND, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DEALS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DEALS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Freshsales confirmed the listDeals outcome.", False),
        BranchDefinition(NOT_FOUND, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_DEAL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DEAL_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Freshsales confirmed the createDeal outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(UNCERTAIN, "The create may have succeeded without a confirmed ID.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_DEAL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DEAL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Freshsales confirmed the updateDeal outcome.", False),
        BranchDefinition(NOT_FOUND, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_DEAL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DEAL_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Freshsales confirmed the deleteDeal outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales could not complete the requested operation.", True),
        BranchDefinition(DEFECT, "Freshsales could not complete the requested operation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Freshsales confirmed the createNote outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the note.", True),
        BranchDefinition(UNCERTAIN, "The note may exist without a confirmed ID.", True),
        BranchDefinition(DEFECT, "The note input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_NOTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Freshsales confirmed the updateNote outcome.", False),
        BranchDefinition(NOT_FOUND, "The note is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the note update.", True),
        BranchDefinition(DEFECT, "The note input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_NOTE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Freshsales confirmed the deleteNote outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the note deletion.", True),
        BranchDefinition(DEFECT, "The note input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_APPOINTMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_APPOINTMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Freshsales confirmed the getAppointment outcome.", False),
        BranchDefinition(NOT_FOUND, "The appointment is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned invalid appointment data.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_APPOINTMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_APPOINTMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Freshsales confirmed the listAppointments outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned invalid appointment data.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_APPOINTMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_APPOINTMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Freshsales confirmed the createAppointment outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(UNCERTAIN, "The appointment may exist without confirmation.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_APPOINTMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_APPOINTMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Freshsales confirmed the updateAppointment outcome.", False),
        BranchDefinition(NOT_FOUND, "The appointment is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_APPOINTMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_APPOINTMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Freshsales confirmed the deleteAppointment outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_SALES_ACTIVITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SALES_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Freshsales confirmed the getSalesActivity outcome.", False),
        BranchDefinition(NOT_FOUND, "The sales activity is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned invalid sales activity data.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SALES_ACTIVITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SALES_ACTIVITIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Freshsales confirmed the listSalesActivities outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Freshsales returned invalid sales activity data.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SALES_ACTIVITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SALES_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Freshsales confirmed the createSalesActivity outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(UNCERTAIN, "The sales activity may exist without confirmation.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SALES_ACTIVITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SALES_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Freshsales confirmed the updateSalesActivity outcome.", False),
        BranchDefinition(NOT_FOUND, "The sales activity is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SALES_ACTIVITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SALES_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Freshsales confirmed the deleteSalesActivity outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Freshsales rejected the request.", True),
        BranchDefinition(DEFECT, "The request input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
