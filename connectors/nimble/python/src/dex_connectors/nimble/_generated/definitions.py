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

CONNECTOR_ID = "nimble"
PROVIDER = "nimble"
LIST_CONTACT_IDS_OPERATION_ID = "listContactIDs"
GET_CONTACT_OPERATION_ID = "getContact"
SEARCH_CONTACT_IDS_OPERATION_ID = "searchContactIDs"
CREATE_CONTACT_OPERATION_ID = "createContact"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
LIST_CONTACT_NOTES_OPERATION_ID = "listContactNotes"
GET_CONTACT_NOTE_OPERATION_ID = "getContactNote"
CREATE_CONTACT_NOTE_OPERATION_ID = "createContactNote"
UPDATE_CONTACT_NOTE_OPERATION_ID = "updateContactNote"
DELETE_CONTACT_NOTE_OPERATION_ID = "deleteContactNote"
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

LIST_CONTACT_IDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_IDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Nimble returned the requested contact ID page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Nimble conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Nimble returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid page input or connection credentials.", True),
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
        BranchDefinition(FOUND, "Nimble returned the selected contact.", False),
        BranchDefinition(NOT_FOUND, "No contact matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Nimble conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Nimble returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid contact ID or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_CONTACT_IDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_CONTACT_IDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Nimble returned matching contact IDs.", False),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Nimble returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid keyword or page input.", True),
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
        BranchDefinition(CREATED, "Nimble created the contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the contact.", True),
        BranchDefinition(DEFECT, "Invalid contact input or credentials.", True),
        BranchDefinition(UNCERTAIN, "Nimble may have created the contact but it could not be confirmed.", True),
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
        BranchDefinition(UPDATED, "Nimble updated the contact.", False),
        BranchDefinition(NOT_FOUND, "Nimble did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Nimble returned an invalid contact.", True),
        BranchDefinition(DEFECT, "Invalid contact input or credentials.", True),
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
        BranchDefinition(DELETED, "Nimble deleted the contact.", False),
        BranchDefinition(NOT_FOUND, "Nimble did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the deletion.", True),
        BranchDefinition(DEFECT, "Invalid contact ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_CONTACT_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Nimble returned the requested note outcome.", False),
        BranchDefinition(NOT_FOUND, "Nimble did not find the note or contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Nimble returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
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
        BranchDefinition(FOUND, "Nimble returned the requested note outcome.", False),
        BranchDefinition(NOT_FOUND, "Nimble did not find the note or contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Nimble returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CONTACT_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Nimble returned the requested note outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the request.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
        BranchDefinition(UNCERTAIN, "Nimble may have created the note but it could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CONTACT_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_NOTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Nimble returned the requested note outcome.", False),
        BranchDefinition(NOT_FOUND, "Nimble did not find the note or contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Nimble returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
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
        BranchDefinition(DELETED, "Nimble returned the requested note outcome.", False),
        BranchDefinition(NOT_FOUND, "Nimble did not find the note or contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Nimble rejected the request.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
