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

CONNECTOR_ID = "elasticsearch"
PROVIDER = "elasticsearch"
CREATE_INDEX_OPERATION_ID = "createIndex"
DELETE_INDEX_OPERATION_ID = "deleteIndex"
GET_INDEX_OPERATION_ID = "getIndex"
LIST_INDICES_OPERATION_ID = "listIndices"
GET_DOCUMENT_OPERATION_ID = "getDocument"
INDEX_DOCUMENT_OPERATION_ID = "indexDocument"
CREATE_DOCUMENT_OPERATION_ID = "createDocument"
UPDATE_DOCUMENT_OPERATION_ID = "updateDocument"
DELETE_DOCUMENT_OPERATION_ID = "deleteDocument"
SEARCH_DOCUMENTS_OPERATION_ID = "searchDocuments"
ABSENT = "absent"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INDEX_NOT_FOUND = "indexNotFound"
INDEXED = "indexed"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PRESENT = "present"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CREATE_INDEX_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INDEX_OPERATION_ID),
    (
        BranchDefinition(PRESENT, "The named index exists.", False),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively denied index creation.", True),
        BranchDefinition(DEFECT, "The index name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_INDEX_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INDEX_OPERATION_ID),
    (
        BranchDefinition(ABSENT, "The named index is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively denied index deletion.", True),
        BranchDefinition(DEFECT, "The index name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_INDEX_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INDEX_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Elasticsearch returned index metadata.", False),
        BranchDefinition(NOT_FOUND, "The named index does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively denied the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Elasticsearch returned malformed or oversized index metadata.", True),
        BranchDefinition(DEFECT, "The index name or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Elasticsearch returned accessible indices.", False),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively denied index listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Elasticsearch returned malformed or oversized index metadata.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DOCUMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Elasticsearch returned the document source.", False),
        BranchDefinition(NOT_FOUND, "The document or index does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Elasticsearch returned malformed or oversized document data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

INDEX_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, INDEX_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(INDEXED, "Elasticsearch stored the requested document at the stable ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively rejected the document replacement.", True),
        BranchDefinition(DEFECT, "Local document input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Elasticsearch confirmed the generated document ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively rejected document creation.", True),
        BranchDefinition(UNCERTAIN, "A document may have been created but its generated ID is unavailable.", True),
        BranchDefinition(DEFECT, "Local document input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Elasticsearch merged the document fields.", False),
        BranchDefinition(NOT_FOUND, "The document or index does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively rejected the update.", True),
        BranchDefinition(DEFECT, "The index, document ID, fields, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(ABSENT, "The document is absent, whether deleted now or already missing.", False),
        BranchDefinition(INDEX_NOT_FOUND, "The requested index does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively rejected the deletion.", True),
        BranchDefinition(DEFECT, "Local document ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEARCH_DOCUMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_DOCUMENTS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Elasticsearch returned a search page, possibly empty.", False),
        BranchDefinition(INDEX_NOT_FOUND, "The requested index does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Elasticsearch conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Elasticsearch returned malformed or oversized search data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
