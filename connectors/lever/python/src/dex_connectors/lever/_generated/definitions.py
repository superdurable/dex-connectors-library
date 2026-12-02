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

CONNECTOR_ID = "lever"
PROVIDER = "lever"
LIST_OPPORTUNITIES_OPERATION_ID = "listOpportunities"
GET_OPPORTUNITY_OPERATION_ID = "getOpportunity"
GET_POSTING_OPERATION_ID = "getPosting"
LIST_POSTINGS_OPERATION_ID = "listPostings"
GET_NOTE_OPERATION_ID = "getNote"
LIST_NOTES_OPERATION_ID = "listNotes"
GET_INTERVIEW_OPERATION_ID = "getInterview"
LIST_INTERVIEWS_OPERATION_ID = "listInterviews"
GET_USER_OPERATION_ID = "getUser"
LIST_USERS_OPERATION_ID = "listUsers"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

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
