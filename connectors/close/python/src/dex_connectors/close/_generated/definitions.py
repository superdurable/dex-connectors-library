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

CONNECTOR_ID = "close"
PROVIDER = "close"
LIST_LEADS_OPERATION_ID = "listLeads"
GET_LEAD_OPERATION_ID = "getLead"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_OPPORTUNITIES_OPERATION_ID = "listOpportunities"
GET_OPPORTUNITY_OPERATION_ID = "getOpportunity"
LIST_TASKS_OPERATION_ID = "listTasks"
GET_TASK_OPERATION_ID = "getTask"
LIST_NOTES_OPERATION_ID = "listNotes"
GET_NOTE_OPERATION_ID = "getNote"
LIST_CALLS_OPERATION_ID = "listCalls"
GET_CALL_OPERATION_ID = "getCall"
LIST_EMAILS_OPERATION_ID = "listEmails"
GET_EMAIL_OPERATION_ID = "getEmail"
LIST_SMS_OPERATION_ID = "listSMS"
GET_SMS_OPERATION_ID = "getSMS"
LIST_MEETINGS_OPERATION_ID = "listMeetings"
GET_MEETING_OPERATION_ID = "getMeeting"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_LEADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LEADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Close returned the requested data.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_LEAD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LEAD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Close returned the requested data.", False),
        BranchDefinition(NOT_FOUND, "Close does not have the requested resource.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Close returned the contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Close returned the contact.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_OPPORTUNITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OPPORTUNITIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Close returned the opportunity page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_OPPORTUNITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Close returned the opportunity.", False),
        BranchDefinition(NOT_FOUND, "The opportunity does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Close returned the task page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Close returned the task.", False),
        BranchDefinition(NOT_FOUND, "The task does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Close returned the note page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_NOTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_NOTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Close returned the note.", False),
        BranchDefinition(NOT_FOUND, "The note does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CALLS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CALLS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Close returned the call page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CALL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CALL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Close returned the call.", False),
        BranchDefinition(NOT_FOUND, "The call activity does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EMAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EMAILS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Close returned the listEmails result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EMAIL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EMAIL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Close returned the getEmail result.", False),
        BranchDefinition(NOT_FOUND, "The email activity does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Close returned the listSMS result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SMS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Close returned the getSMS result.", False),
        BranchDefinition(NOT_FOUND, "The SMS activity does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_MEETINGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_MEETINGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Close returned the listMeetings result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_MEETING_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MEETING_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Close returned the getMeeting result.", False),
        BranchDefinition(NOT_FOUND, "The meeting activity does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
