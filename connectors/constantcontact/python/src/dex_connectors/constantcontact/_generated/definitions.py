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

CONNECTOR_ID = "constantcontact"
PROVIDER = "constantcontact"
GET_SEGMENT_OPERATION_ID = "getSegment"
LIST_SEGMENTS_OPERATION_ID = "listSegments"
CREATE_SEGMENT_OPERATION_ID = "createSegment"
UPDATE_SEGMENT_OPERATION_ID = "updateSegment"
DELETE_SEGMENT_OPERATION_ID = "deleteSegment"
GET_ACTIVITY_OPERATION_ID = "getActivity"
LIST_ACTIVITIES_OPERATION_ID = "listActivities"
CREATE_CONTACT_OPERATION_ID = "createContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
GET_CONTACT_OPERATION_ID = "getContact"
GET_CONTACT_LIST_OPERATION_ID = "getContactList"
LIST_CONTACT_LISTS_OPERATION_ID = "listContactLists"
CREATE_CONTACT_LIST_OPERATION_ID = "createContactList"
UPDATE_CONTACT_LIST_OPERATION_ID = "updateContactList"
DELETE_CONTACT_LIST_OPERATION_ID = "deleteContactList"
ACCEPTED = "accepted"
ALREADY_EXISTS = "alreadyExists"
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

GET_SEGMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Constant Contact returned the segment.", False),
        BranchDefinition(NOT_FOUND, "The segment does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed segment JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SEGMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SEGMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Constant Contact returned a segment page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed segment JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Constant Contact created the segment.", False),
        BranchDefinition(UNCERTAIN, "An earlier segment creation could not be confirmed after the send cap.", True),
        BranchDefinition(ALREADY_EXISTS, "No longer selected; a 409 cannot prove this segment was not created.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected creation.", True),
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

UPDATE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Constant Contact updated the segment.", False),
        BranchDefinition(NOT_FOUND, "The segment does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed segment JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Constant Contact deleted the segment.", False),
        BranchDefinition(NOT_FOUND, "The segment does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_ACTIVITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Constant Contact returned the activity.", False),
        BranchDefinition(NOT_FOUND, "The activity is absent or older than ten days.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed activity JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACTIVITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACTIVITIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Constant Contact returned recent activities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed activity JSON.", True),
        BranchDefinition(DEFECT, "Credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Constant Contact created the contact.", False),
        BranchDefinition(UNCERTAIN, "An earlier contact creation could not be confirmed after the send cap.", True),
        BranchDefinition(ALREADY_EXISTS, "No longer selected; a 409 cannot prove this contact was not created.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the creation.", True),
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

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Constant Contact returned a page of contacts.", False),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Constant Contact updated the contact.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed contact JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Constant Contact deleted the contact.", False),
        BranchDefinition(NOT_FOUND, "The contact was already absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the deletion.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Constant Contact returned the contact.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_LIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_LIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Constant Contact returned the list.", False),
        BranchDefinition(NOT_FOUND, "The list does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_LISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_LISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Constant Contact returned a page of lists.", False),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Constant Contact returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CONTACT_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_LIST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Constant Contact created the list.", False),
        BranchDefinition(UNCERTAIN, "An earlier list creation could not be confirmed after the send cap.", True),
        BranchDefinition(ALREADY_EXISTS, "No longer selected; a 409 cannot prove this list was not created.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the request.", True),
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

UPDATE_CONTACT_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_LIST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Constant Contact updated the list.", False),
        BranchDefinition(NOT_FOUND, "The list does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTACT_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_LIST_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "Constant Contact accepted the list deletion.", False),
        BranchDefinition(NOT_FOUND, "The list does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Constant Contact rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
