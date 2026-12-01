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

CONNECTOR_ID = "algolia"
PROVIDER = "algolia"
DELETE_OBJECT_OPERATION_ID = "deleteObject"
GET_OBJECT_OPERATION_ID = "getObject"
LIST_INDICES_OPERATION_ID = "listIndices"
PARTIAL_UPDATE_OBJECT_OPERATION_ID = "partialUpdateObject"
SAVE_OBJECT_OPERATION_ID = "saveObject"
SEARCH_OPERATION_ID = "search"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MISSING = "missing"
PROVIDER_REJECTED = "providerRejected"
SAVED = "saved"
SEARCHED = "searched"
UPDATED = "updated"

DELETE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Algolia queued the deletion task.", False),
        BranchDefinition(PROVIDER_REJECTED, "Algolia rejected the deletion or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Algolia returned malformed or oversized task data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_OBJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OBJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Algolia returned the record.", False),
        BranchDefinition(MISSING, "No record has the specified object ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Algolia rejected the lookup or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Algolia returned malformed or oversized record data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INDICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INDICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Algolia returned an index page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Algolia rejected the listing or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Algolia returned malformed or oversized index data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

PARTIAL_UPDATE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PARTIAL_UPDATE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Algolia queued the attribute update.", False),
        BranchDefinition(PROVIDER_REJECTED, "Algolia rejected the update or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Algolia returned malformed or oversized task data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SAVE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SAVE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(SAVED, "Algolia accepted the replacement task.", False),
        BranchDefinition(PROVIDER_REJECTED, "Algolia rejected the record or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Algolia returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEARCH_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Algolia returned a hit page, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Algolia rejected the search or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Algolia returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
