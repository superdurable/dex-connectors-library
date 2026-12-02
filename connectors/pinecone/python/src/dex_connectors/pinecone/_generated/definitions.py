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

CONNECTOR_ID = "pinecone"
PROVIDER = "pinecone"
UPSERT_VECTORS_OPERATION_ID = "upsertVectors"
QUERY_VECTORS_OPERATION_ID = "queryVectors"
FETCH_VECTORS_OPERATION_ID = "fetchVectors"
LIST_VECTOR_IDS_OPERATION_ID = "listVectorIDs"
DESCRIBE_INDEX_STATS_OPERATION_ID = "describeIndexStats"
UPDATE_VECTOR_OPERATION_ID = "updateVector"
DELETE_VECTORS_OPERATION_ID = "deleteVectors"
CLEAR_NAMESPACE_OPERATION_ID = "clearNamespace"
CLEARED = "cleared"
DEFECT = "defect"
DELETED = "deleted"
DESCRIBED = "described"
FETCHED = "fetched"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
PROVIDER_REJECTED = "providerRejected"
QUERIED = "queried"
UPDATED = "updated"
UPSERTED = "upserted"

UPSERT_VECTORS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_VECTORS_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "Upsert vector IDs by absolute replacement in one namespace.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected; a malformed or oversized upsert response is an unknown outcome that retries the safe upsert.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

QUERY_VECTORS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, QUERY_VECTORS_OPERATION_ID),
    (
        BranchDefinition(QUERIED, "Find nearest vectors in one namespace.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

FETCH_VECTORS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, FETCH_VECTORS_OPERATION_ID),
    (
        BranchDefinition(FETCHED, "Selected vectors were fetched.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinecone rejected the fetch.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinecone returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_VECTOR_IDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_VECTOR_IDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Vector IDs were listed.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinecone rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinecone returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DESCRIBE_INDEX_STATS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, DESCRIBE_INDEX_STATS_OPERATION_ID),
    (
        BranchDefinition(DESCRIBED, "Index statistics were read.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinecone rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinecone returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_VECTOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_VECTOR_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The vector was updated.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinecone rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinecone returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_VECTORS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_VECTORS_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Selected vectors were deleted.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinecone rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinecone returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CLEAR_NAMESPACE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CLEAR_NAMESPACE_OPERATION_ID),
    (
        BranchDefinition(CLEARED, "The namespace was cleared.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinecone rejected the clear.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinecone returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
