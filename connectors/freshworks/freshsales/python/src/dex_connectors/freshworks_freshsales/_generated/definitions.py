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

CONNECTOR_ID = "freshsales"
PROVIDER = "freshsales"
LIST_CONTACT_VIEWS_OPERATION_ID = "listContactViews"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
LIST_ACCOUNT_VIEWS_OPERATION_ID = "listAccountViews"
GET_ACCOUNT_OPERATION_ID = "getAccount"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
LIST_DEAL_VIEWS_OPERATION_ID = "listDealViews"
GET_DEAL_OPERATION_ID = "getDeal"
LIST_DEALS_OPERATION_ID = "listDeals"
GET_APPOINTMENT_OPERATION_ID = "getAppointment"
LIST_APPOINTMENTS_OPERATION_ID = "listAppointments"
GET_SALES_ACTIVITY_OPERATION_ID = "getSalesActivity"
LIST_SALES_ACTIVITIES_OPERATION_ID = "listSalesActivities"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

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
