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

CONNECTOR_ID = "getresponse"
PROVIDER = "getresponse"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_CONTACT_OPERATION_ID = "getContact"
CREATE_CONTACT_OPERATION_ID = "createContact"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
ACCEPTED = "accepted"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "GetResponse returned the selected contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "GetResponse conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "GetResponse returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "GetResponse returned contact metadata.", False),
        BranchDefinition(NOT_FOUND, "No contact with this ID is visible to the API user.", True),
        BranchDefinition(PROVIDER_REJECTED, "GetResponse conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "GetResponse returned malformed or oversized JSON.", True),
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
        BranchDefinition(ACCEPTED, "GetResponse accepted the contact for processing.", False),
        BranchDefinition(PROVIDER_REJECTED, "GetResponse definitively rejected the contact.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The contact may have been queued without confirmation.", True),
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
        BranchDefinition(UPDATED, "GetResponse updated the contact.", False),
        BranchDefinition(NOT_FOUND, "No contact with this ID is visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GetResponse definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility; damaged update responses now retry.", True),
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
        BranchDefinition(DELETED, "GetResponse deleted the contact.", False),
        BranchDefinition(NOT_FOUND, "No contact with this ID is visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GetResponse definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
