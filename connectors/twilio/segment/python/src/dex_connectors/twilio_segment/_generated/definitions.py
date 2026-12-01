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

CONNECTOR_ID = "segment"
PROVIDER = "segment"
CREATE_SOURCE_OPERATION_ID = "createSource"
DELETE_SOURCE_OPERATION_ID = "deleteSource"
GET_SOURCE_OPERATION_ID = "getSource"
LIST_SOURCES_OPERATION_ID = "listSources"
UPDATE_SOURCE_OPERATION_ID = "updateSource"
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

CREATE_SOURCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SOURCE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Segment created the Source and returned its identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Segment definitively rejected the first create request.", True),
        BranchDefinition(UNCERTAIN, "The create may have succeeded but no Source ID was confirmed.", True),
        BranchDefinition(DEFECT, "Source input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_SOURCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SOURCE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Segment deleted the Source or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Segment definitively rejected the deletion.", True),
        BranchDefinition(DEFECT, "Source ID or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_SOURCE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SOURCE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Segment returned the Source.", False),
        BranchDefinition(NOT_FOUND, "Segment did not expose the Source.", True),
        BranchDefinition(PROVIDER_REJECTED, "Segment conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Segment returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SOURCES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SOURCES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Segment returned a page of Sources.", False),
        BranchDefinition(PROVIDER_REJECTED, "Segment definitively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Segment returned malformed or oversized list JSON.", True),
        BranchDefinition(DEFECT, "Pagination or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_SOURCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SOURCE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Segment updated the Source.", False),
        BranchDefinition(NOT_FOUND, "Segment did not expose the Source.", True),
        BranchDefinition(PROVIDER_REJECTED, "Segment definitively rejected the update.", True),
        BranchDefinition(DEFECT, "Source input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
