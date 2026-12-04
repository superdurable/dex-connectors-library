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

CONNECTOR_ID = "lever"
PROVIDER = "lever"
LIST_OPPORTUNITIES_OPERATION_ID = "listOpportunities"
GET_OPPORTUNITY_OPERATION_ID = "getOpportunity"
UPDATE_OPPORTUNITY_STAGE_OPERATION_ID = "updateOpportunityStage"
SET_OPPORTUNITY_ARCHIVE_STATE_OPERATION_ID = "setOpportunityArchiveState"
CREATE_OPPORTUNITY_OPERATION_ID = "createOpportunity"
GET_POSTING_OPERATION_ID = "getPosting"
LIST_POSTINGS_OPERATION_ID = "listPostings"
CREATE_POSTING_OPERATION_ID = "createPosting"
UPDATE_POSTING_OPERATION_ID = "updatePosting"
GET_NOTE_OPERATION_ID = "getNote"
LIST_NOTES_OPERATION_ID = "listNotes"
CREATE_NOTE_OPERATION_ID = "createNote"
UPDATE_NOTE_OPERATION_ID = "updateNote"
DELETE_NOTE_OPERATION_ID = "deleteNote"
GET_INTERVIEW_OPERATION_ID = "getInterview"
LIST_INTERVIEWS_OPERATION_ID = "listInterviews"
CREATE_INTERVIEW_OPERATION_ID = "createInterview"
UPDATE_INTERVIEW_OPERATION_ID = "updateInterview"
DELETE_INTERVIEW_OPERATION_ID = "deleteInterview"
GET_USER_OPERATION_ID = "getUser"
LIST_USERS_OPERATION_ID = "listUsers"
CREATE_USER_OPERATION_ID = "createUser"
UPDATE_USER_OPERATION_ID = "updateUser"
DEACTIVATE_USER_OPERATION_ID = "deactivateUser"
REACTIVATE_USER_OPERATION_ID = "reactivateUser"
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

LIST_OPPORTUNITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OPPORTUNITIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Lever returned the opportunity page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_OPPORTUNITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Lever returned the opportunity.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the opportunity.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_OPPORTUNITY_STAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_OPPORTUNITY_STAGE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The opportunity now holds the requested stage.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the opportunity.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the stage update.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned malformed or oversized read-back JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_OPPORTUNITY_ARCHIVE_STATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_OPPORTUNITY_ARCHIVE_STATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The opportunity now holds the requested archive state.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the opportunity.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the archive change.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned malformed or oversized read-back JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Lever confirmed the new opportunity ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the create request.", True),
        BranchDefinition(UNCERTAIN, "Lever may have created an opportunity but no ID was confirmed at the send cap.", True),
        BranchDefinition(DEFECT, "Local input, credentials, or dispatch checkpoint are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_POSTING_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_POSTING_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Lever returned the posting.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the posting.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned malformed or oversized posting JSON.", True),
        BranchDefinition(DEFECT, "Posting ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_POSTINGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_POSTINGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Lever returned the postings.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned malformed or oversized posting JSON.", True),
        BranchDefinition(DEFECT, "Posting filter or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_POSTING_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_POSTING_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Lever confirmed the new posting.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "Lever may have created the posting but no ID was confirmed at the send cap.", True),
        BranchDefinition(DEFECT, "Posting input or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_POSTING_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_POSTING_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Lever confirmed the requested title and state.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the posting.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever conclusively rejected the update.", True),
        BranchDefinition(DEFECT, "Posting input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_NOTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_NOTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Lever returned the note.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned invalid note metadata.", True),
        BranchDefinition(DEFECT, "Note or opportunity ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Lever returned the notes.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned invalid notes JSON.", True),
        BranchDefinition(DEFECT, "Opportunity ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Lever confirmed the note ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected note creation.", True),
        BranchDefinition(UNCERTAIN, "The note may exist but Lever did not confirm its ID at the send cap.", True),
        BranchDefinition(DEFECT, "Input or dispatch checkpoint is invalid.", True),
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
        BranchDefinition(UPDATED, "Lever confirmed the note ID.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected note replacement.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Lever deleted the note or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_INTERVIEW_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INTERVIEW_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Lever returned the interview.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the interview.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned invalid interview JSON.", True),
        BranchDefinition(DEFECT, "Interview or opportunity ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INTERVIEWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INTERVIEWS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Lever returned the interviews.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned invalid interviews JSON.", True),
        BranchDefinition(DEFECT, "Opportunity ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_INTERVIEW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INTERVIEW_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Lever confirmed the interview ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected scheduling.", True),
        BranchDefinition(UNCERTAIN, "The interview may exist but its ID was not confirmed at the send cap.", True),
        BranchDefinition(DEFECT, "Input or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_INTERVIEW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INTERVIEW_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Lever confirmed the replacement.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the interview.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the replacement.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_INTERVIEW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INTERVIEW_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The interview is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Lever returned the user.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned invalid user JSON.", True),
        BranchDefinition(DEFECT, "User ID or credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Lever returned the users.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lever returned invalid users JSON.", True),
        BranchDefinition(DEFECT, "Email filter or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_USER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Lever confirmed the user ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected user creation.", True),
        BranchDefinition(UNCERTAIN, "The user may exist but its ID was not confirmed at the send cap.", True),
        BranchDefinition(DEFECT, "Input or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_USER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Lever confirmed the user replacement.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected the replacement.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DEACTIVATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DEACTIVATE_USER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The user is inactive.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected deactivation.", True),
        BranchDefinition(DEFECT, "User ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REACTIVATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REACTIVATE_USER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The user is active.", False),
        BranchDefinition(NOT_FOUND, "Lever did not expose the user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lever rejected reactivation.", True),
        BranchDefinition(DEFECT, "User ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
