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

CONNECTOR_ID = "harvest"
PROVIDER = "harvest"
GET_COMPANY_OPERATION_ID = "getCompany"
LIST_CLIENTS_OPERATION_ID = "listClients"
GET_CLIENT_OPERATION_ID = "getClient"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_TASKS_OPERATION_ID = "listTasks"
GET_TASK_OPERATION_ID = "getTask"
LIST_INVOICES_OPERATION_ID = "listInvoices"
GET_INVOICE_OPERATION_ID = "getInvoice"
LIST_EXPENSES_OPERATION_ID = "listExpenses"
GET_EXPENSE_OPERATION_ID = "getExpense"
LIST_ESTIMATES_OPERATION_ID = "listEstimates"
GET_ESTIMATE_OPERATION_ID = "getEstimate"
LIST_USERS_OPERATION_ID = "listUsers"
GET_USER_OPERATION_ID = "getUser"
GET_CURRENT_USER_OPERATION_ID = "getCurrentUser"
LIST_PROJECTS_OPERATION_ID = "listProjects"
GET_TIME_ENTRY_OPERATION_ID = "getTimeEntry"
GET_PROJECT_OPERATION_ID = "getProject"
LIST_TIME_ENTRIES_OPERATION_ID = "listTimeEntries"
DELETE_CLIENT_OPERATION_ID = "deleteClient"
DELETE_PROJECT_OPERATION_ID = "deleteProject"
DELETE_TIME_ENTRY_OPERATION_ID = "deleteTimeEntry"
DELETE_TIME_ENTRY_EXTERNAL_REFERENCE_OPERATION_ID = "deleteTimeEntryExternalReference"
DELETE_USER_OPERATION_ID = "deleteUser"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
DELETE_TASK_OPERATION_ID = "deleteTask"
DELETE_INVOICE_OPERATION_ID = "deleteInvoice"
DELETE_EXPENSE_OPERATION_ID = "deleteExpense"
DELETE_ESTIMATE_OPERATION_ID = "deleteEstimate"
UPDATE_CLIENT_OPERATION_ID = "updateClient"
UPDATE_PROJECT_OPERATION_ID = "updateProject"
UPDATE_TIME_ENTRY_OPERATION_ID = "updateTimeEntry"
UPDATE_USER_OPERATION_ID = "updateUser"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
UPDATE_COMPANY_OPERATION_ID = "updateCompany"
UPDATE_TASK_OPERATION_ID = "updateTask"
UPDATE_INVOICE_OPERATION_ID = "updateInvoice"
UPDATE_EXPENSE_OPERATION_ID = "updateExpense"
UPDATE_ESTIMATE_OPERATION_ID = "updateEstimate"
STOP_TIME_ENTRY_OPERATION_ID = "stopTimeEntry"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
STOPPED = "stopped"
UPDATED = "updated"

GET_COMPANY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COMPANY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest returned the company settings.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the company read.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CLIENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CLIENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest returned the client page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the client read.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CLIENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CLIENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest returned the client.", False),
        BranchDefinition(NOT_FOUND, "The client ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the client read.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest confirmed the contact result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the contact result.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TASKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TASKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest confirmed the task result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the task operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TASK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TASK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the task result.", False),
        BranchDefinition(NOT_FOUND, "The task ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the task operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INVOICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INVOICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest confirmed the invoice result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the invoice operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INVOICE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INVOICE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the invoice result.", False),
        BranchDefinition(NOT_FOUND, "The invoice ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the invoice operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EXPENSES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EXPENSES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest confirmed the expense result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the expense operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EXPENSE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EXPENSE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the expense result.", False),
        BranchDefinition(NOT_FOUND, "The expense ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the expense operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ESTIMATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ESTIMATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest confirmed the estimate result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the estimate operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ESTIMATE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ESTIMATE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the estimate result.", False),
        BranchDefinition(NOT_FOUND, "The estimate ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the estimate operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest confirmed the user result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the user result.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CURRENT_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CURRENT_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the user result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest returned the requested data.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TIME_ENTRY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TIME_ENTRY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest confirmed the time-entry result.", False),
        BranchDefinition(NOT_FOUND, "The time entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PROJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Harvest returned the project.", False),
        BranchDefinition(NOT_FOUND, "The project ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the project read.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned unusable JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TIME_ENTRIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TIME_ENTRIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Harvest returned the requested data.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Harvest returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_CLIENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CLIENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest deleted the client.", False),
        BranchDefinition(NOT_FOUND, "The client ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the client deletion.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest deleted the project.", False),
        BranchDefinition(NOT_FOUND, "The project ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the project deletion.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_TIME_ENTRY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TIME_ENTRY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the time-entry result.", False),
        BranchDefinition(NOT_FOUND, "The time entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_TIME_ENTRY_EXTERNAL_REFERENCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TIME_ENTRY_EXTERNAL_REFERENCE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the time-entry result.", False),
        BranchDefinition(NOT_FOUND, "The time entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_USER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the user result.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the contact result.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TASK_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the task result.", False),
        BranchDefinition(NOT_FOUND, "The task ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the task operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INVOICE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the invoice result.", False),
        BranchDefinition(NOT_FOUND, "The invoice ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the invoice operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_EXPENSE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_EXPENSE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the expense result.", False),
        BranchDefinition(NOT_FOUND, "The expense ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the expense operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_ESTIMATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ESTIMATE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Harvest confirmed the estimate result.", False),
        BranchDefinition(NOT_FOUND, "The estimate ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the estimate operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CLIENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CLIENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest updated the client.", False),
        BranchDefinition(NOT_FOUND, "The client ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the client update.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest updated the project.", False),
        BranchDefinition(NOT_FOUND, "The project ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the project update.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_TIME_ENTRY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TIME_ENTRY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest confirmed the time-entry result.", False),
        BranchDefinition(NOT_FOUND, "The time entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_USER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest confirmed the user result.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest confirmed the contact result.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_COMPANY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_COMPANY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest updated company settings.", False),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the company update.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TASK_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest confirmed the task result.", False),
        BranchDefinition(NOT_FOUND, "The task ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the task operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_INVOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INVOICE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest confirmed the invoice result.", False),
        BranchDefinition(NOT_FOUND, "The invoice ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the invoice operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_EXPENSE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_EXPENSE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest confirmed the expense result.", False),
        BranchDefinition(NOT_FOUND, "The expense ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the expense operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_ESTIMATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ESTIMATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Harvest confirmed the estimate result.", False),
        BranchDefinition(NOT_FOUND, "The estimate ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the estimate operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

STOP_TIME_ENTRY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, STOP_TIME_ENTRY_OPERATION_ID),
    (
        BranchDefinition(STOPPED, "Harvest confirmed the time-entry result.", False),
        BranchDefinition(NOT_FOUND, "The time entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Harvest rejected the operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
