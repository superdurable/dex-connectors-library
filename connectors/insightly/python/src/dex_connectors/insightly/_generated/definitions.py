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

CONNECTOR_ID = "insightly"
PROVIDER = "insightly"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_RECORDS_OPERATION_ID = "listRecords"
GET_RECORD_OPERATION_ID = "getRecord"
SEARCH_RECORDS_OPERATION_ID = "searchRecords"
CREATE_RECORD_OPERATION_ID = "createRecord"
UPDATE_RECORD_OPERATION_ID = "updateRecord"
DELETE_RECORD_OPERATION_ID = "deleteRecord"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SEARCHED = "searched"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Insightly returned the requested contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Insightly conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Insightly returned malformed or oversized JSON.", True),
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
        BranchDefinition(FOUND, "Insightly returned the selected contact.", False),
        BranchDefinition(NOT_FOUND, "No contact matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Insightly conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Insightly returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid contact ID or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_RECORDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RECORDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Insightly returned the record page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Insightly rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Insightly returned invalid record JSON.", True),
        BranchDefinition(DEFECT, "The resource or page input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_RECORD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RECORD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Insightly returned the record.", False),
        BranchDefinition(NOT_FOUND, "Insightly found no record with the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Insightly rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Insightly returned invalid record JSON.", True),
        BranchDefinition(DEFECT, "The resource or ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_RECORDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_RECORDS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Insightly returned the matching record page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Insightly rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Insightly returned invalid search JSON.", True),
        BranchDefinition(DEFECT, "The resource, search field, or page input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_RECORD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Insightly created the record.", False),
        BranchDefinition(PROVIDER_REJECTED, "Insightly rejected the create.", True),
        BranchDefinition(DEFECT, "The resource, fields, or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "A bounded create could not be confirmed after its send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_RECORD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Insightly updated the record.", False),
        BranchDefinition(NOT_FOUND, "Insightly found no record with the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Insightly rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Insightly returned invalid updated JSON.", True),
        BranchDefinition(DEFECT, "The resource, ID, fields, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_RECORD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The record was deleted or was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Insightly rejected the delete.", True),
        BranchDefinition(DEFECT, "The resource, ID, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
