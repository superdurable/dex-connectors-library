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
DELETE_LEAD_OPERATION_ID = "deleteLead"
UPDATE_LEAD_OPERATION_ID = "updateLead"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_OPPORTUNITY_OPERATION_ID = "deleteOpportunity"
UPDATE_OPPORTUNITY_OPERATION_ID = "updateOpportunity"
DELETE_TASK_OPERATION_ID = "deleteTask"
UPDATE_TASK_OPERATION_ID = "updateTask"
DELETE_NOTE_OPERATION_ID = "deleteNote"
UPDATE_NOTE_OPERATION_ID = "updateNote"
DELETE_CALL_OPERATION_ID = "deleteCall"
UPDATE_CALL_OPERATION_ID = "updateCall"
DELETE_EMAIL_OPERATION_ID = "deleteEmail"
UPDATE_EMAIL_DRAFT_OPERATION_ID = "updateEmailDraft"
DELETE_SMS_OPERATION_ID = "deleteSMS"
UPDATE_SMS_DRAFT_OPERATION_ID = "updateSMSDraft"
DELETE_MEETING_OPERATION_ID = "deleteMeeting"
UPDATE_MEETING_OPERATION_ID = "updateMeeting"
SEND_EMAIL_DRAFT_OPERATION_ID = "sendEmailDraft"
SEND_SMS_DRAFT_OPERATION_ID = "sendSMSDraft"
CREATE_SMS_OPERATION_ID = "createSMS"
CREATE_EMAIL_OPERATION_ID = "createEmail"
LOG_CALL_OPERATION_ID = "logCall"
CREATE_NOTE_OPERATION_ID = "createNote"
CREATE_TASK_OPERATION_ID = "createTask"
CREATE_OPPORTUNITY_OPERATION_ID = "createOpportunity"
CREATE_LEAD_OPERATION_ID = "createLead"
CREATE_CONTACT_OPERATION_ID = "createContact"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
LOGGED = "logged"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SENT = "sent"
UNCERTAIN = "uncertain"
UPDATED = "updated"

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

DELETE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_LEAD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close accepted deletion or the lead is already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updated lead.", False),
        BranchDefinition(NOT_FOUND, "The lead does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close accepted deletion or the contact is already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updated contact.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close accepted deletion or the opportunity is already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updated opportunity.", False),
        BranchDefinition(NOT_FOUND, "The opportunity does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TASK_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close accepted deletion or the task is already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TASK_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updated task.", False),
        BranchDefinition(NOT_FOUND, "The task does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_NOTE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close accepted deletion or the note is already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_NOTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updated note.", False),
        BranchDefinition(NOT_FOUND, "The note does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CALL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CALL_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close accepted deletion or the call is already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CALL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CALL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updated call.", False),
        BranchDefinition(NOT_FOUND, "The call activity does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_EMAIL_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close returned the deleteEmail result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_EMAIL_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_EMAIL_DRAFT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updateEmailDraft result.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SMS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SMS_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close returned the deleteSMS result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_SMS_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SMS_DRAFT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updateSMSDraft result.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_MEETING_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_MEETING_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Close returned the deleteMeeting result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Close returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_MEETING_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_MEETING_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Close returned the updateMeeting result.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_EMAIL_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_EMAIL_DRAFT_OPERATION_ID),
    (
        BranchDefinition(SENT, "Close accepted the email into outbox or sent it.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected sending.", True),
        BranchDefinition(UNCERTAIN, "The email may have been sent but confirmation is unavailable.", True),
        BranchDefinition(DEFECT, "The draft ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_SMS_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_SMS_DRAFT_OPERATION_ID),
    (
        BranchDefinition(SENT, "Close accepted the SMS into outbox or sent it.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected sending.", True),
        BranchDefinition(UNCERTAIN, "The SMS may have been sent but confirmation is unavailable.", True),
        BranchDefinition(DEFECT, "The draft ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_SMS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SMS_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Close returned the createSMS result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "The SMS may have been created or sent but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_EMAIL_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Close returned the createEmail result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "The email may have been created or sent but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LOG_CALL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, LOG_CALL_OPERATION_ID),
    (
        BranchDefinition(LOGGED, "Close returned the logged call.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the call log.", True),
        BranchDefinition(UNCERTAIN, "The call may have been logged but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Close returned the created note.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "The note may have been created but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TASK_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Close returned the created task.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "The task may have been created but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Close returned the created opportunity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "The opportunity may have been created but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Close returned the created lead.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "The lead may have been created but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Close returned the created contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Close conclusively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "The contact may have been created but its identity could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
