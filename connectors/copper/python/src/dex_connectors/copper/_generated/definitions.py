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

CONNECTOR_ID = "copper"
PROVIDER = "copper"
CREATE_COMPANY_OPERATION_ID = "createCompany"
GET_COMPANY_OPERATION_ID = "getCompany"
LIST_COMPANIES_OPERATION_ID = "listCompanies"
UPDATE_COMPANY_OPERATION_ID = "updateCompany"
DELETE_COMPANY_OPERATION_ID = "deleteCompany"
CREATE_PERSON_OPERATION_ID = "createPerson"
GET_PERSON_OPERATION_ID = "getPerson"
LIST_PEOPLE_OPERATION_ID = "listPeople"
UPDATE_PERSON_OPERATION_ID = "updatePerson"
DELETE_PERSON_OPERATION_ID = "deletePerson"
LIST_CUSTOMER_SOURCES_OPERATION_ID = "listCustomerSources"
LIST_LEAD_STATUSES_OPERATION_ID = "listLeadStatuses"
LIST_USERS_OPERATION_ID = "listUsers"
CREATE_TASK_OPERATION_ID = "createTask"
LIST_TASKS_OPERATION_ID = "listTasks"
UPDATE_TASK_OPERATION_ID = "updateTask"
DELETE_TASK_OPERATION_ID = "deleteTask"
GET_TASK_OPERATION_ID = "getTask"
CREATE_PROJECT_OPERATION_ID = "createProject"
LIST_PROJECTS_OPERATION_ID = "listProjects"
UPDATE_PROJECT_OPERATION_ID = "updateProject"
DELETE_PROJECT_OPERATION_ID = "deleteProject"
GET_PROJECT_OPERATION_ID = "getProject"
CREATE_OPPORTUNITY_OPERATION_ID = "createOpportunity"
LIST_OPPORTUNITIES_OPERATION_ID = "listOpportunities"
UPDATE_OPPORTUNITY_OPERATION_ID = "updateOpportunity"
DELETE_OPPORTUNITY_OPERATION_ID = "deleteOpportunity"
GET_OPPORTUNITY_OPERATION_ID = "getOpportunity"
CREATE_LEAD_OPERATION_ID = "createLead"
LIST_LEADS_OPERATION_ID = "listLeads"
UPDATE_LEAD_OPERATION_ID = "updateLead"
DELETE_LEAD_OPERATION_ID = "deleteLead"
GET_LEAD_OPERATION_ID = "getLead"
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

CREATE_COMPANY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_COMPANY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Copper created the company.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected creation.", True),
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

GET_COMPANY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COMPANY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Copper returned the company.", False),
        BranchDefinition(NOT_FOUND, "No company matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned invalid company JSON.", True),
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
        BranchDefinition(LISTED, "Copper returned a page of companies.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized companies JSON.", True),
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
        BranchDefinition(UPDATED, "Copper updated the company.", False),
        BranchDefinition(NOT_FOUND, "No company matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the update.", True),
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
        BranchDefinition(DELETED, "Copper deleted the company.", False),
        BranchDefinition(NOT_FOUND, "No company matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_PERSON_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PERSON_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Copper created the person.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected creation.", True),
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

GET_PERSON_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PERSON_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Copper returned the person.", False),
        BranchDefinition(NOT_FOUND, "No person matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned invalid person JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PEOPLE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PEOPLE_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned a page of people.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized people JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_PERSON_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PERSON_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Copper updated the person.", False),
        BranchDefinition(NOT_FOUND, "No person matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the update.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PERSON_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PERSON_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Copper deleted the person.", False),
        BranchDefinition(NOT_FOUND, "No person matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_CUSTOMER_SOURCES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOMER_SOURCES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned customer sources.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LEAD_STATUSES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LEAD_STATUSES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned lead statuses.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned a page of users.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized users JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TASK_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Copper created the task.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected creation.", True),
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

LIST_TASKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TASKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned a page of tasks.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized tasks JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TASK_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Copper updated the task.", False),
        BranchDefinition(NOT_FOUND, "No task matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the update.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TASK_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Copper deleted the task.", False),
        BranchDefinition(NOT_FOUND, "No task matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_TASK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TASK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Copper returned the selected task.", False),
        BranchDefinition(NOT_FOUND, "No task matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Copper created the project.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected creation.", True),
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

LIST_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned a page of projects.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized projects JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Copper updated the project.", False),
        BranchDefinition(NOT_FOUND, "No project matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the update.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Copper deleted the project.", False),
        BranchDefinition(NOT_FOUND, "No project matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_PROJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Copper returned the selected project.", False),
        BranchDefinition(NOT_FOUND, "No project matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Copper created the opportunity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected creation.", True),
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

LIST_OPPORTUNITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OPPORTUNITIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned a page of opportunities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized opportunities JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Copper updated the opportunity.", False),
        BranchDefinition(NOT_FOUND, "No opportunity matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the update.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Copper deleted the opportunity.", False),
        BranchDefinition(NOT_FOUND, "No opportunity matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_OPPORTUNITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Copper returned the selected opportunity.", False),
        BranchDefinition(NOT_FOUND, "No opportunity matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Copper created the lead.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected creation.", True),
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

LIST_LEADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LEADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Copper returned a page of leads.", False),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized leads JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Copper updated the lead.", False),
        BranchDefinition(NOT_FOUND, "No lead matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the update.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_LEAD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Copper deleted the lead.", False),
        BranchDefinition(NOT_FOUND, "No lead matches the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_LEAD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LEAD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Copper returned the selected lead.", False),
        BranchDefinition(NOT_FOUND, "No lead matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Copper conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Copper returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
