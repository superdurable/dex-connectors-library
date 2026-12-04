# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ClearNamespaceInput, DeleteVectorsInput, DescribeIndexStatsInput, FetchVectorsInput, FetchedVector, FetchedVectors, IndexStats, ListVectorIDsInput, QueryVectorsInput, QueryVectorsOutput, UpdateVectorInput, UpsertVectorsInput, UpsertVectorsOutput, Vector, VectorAction, VectorIDPage
from .definitions import CONNECTOR_ID, CLEARED, CLEAR_NAMESPACE_DEFINITION, DEFECT, DELETED, DELETE_VECTORS_DEFINITION, DESCRIBED, DESCRIBE_INDEX_STATS_DEFINITION, FETCHED, FETCH_VECTORS_DEFINITION, INVALID_RESPONSE, LISTED, LIST_VECTOR_IDS_DEFINITION, PROVIDER_REJECTED, QUERIED, QUERY_VECTORS_DEFINITION, UPDATED, UPDATE_VECTOR_DEFINITION, UPSERTED, UPSERT_VECTORS_DEFINITION

def upsert_vectors_upserted(value: UpsertVectorsOutput, failure: Failure | None = None) -> Case[UpsertVectorsOutput]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_vectors_upserted, '__module__', "dex_connectors.pinecone.pineconemock")

def upsert_vectors_provider_rejected(value: UpsertVectorsOutput, failure: Failure | None = None) -> Case[UpsertVectorsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_vectors_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def upsert_vectors_invalid_response(value: UpsertVectorsOutput, failure: Failure | None = None) -> Case[UpsertVectorsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_vectors_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def upsert_vectors_defect(value: UpsertVectorsOutput, failure: Failure | None = None) -> Case[UpsertVectorsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_vectors_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def upsert_vectors_retry(failure: Failure, after_seconds: float = 0) -> Case[UpsertVectorsOutput]:
    return Case.retry(failure, after_seconds)

setattr(upsert_vectors_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def upsert_vectors_default_upsert_vectors() -> Case[UpsertVectorsOutput]:
    return Case.branch_result(UPSERTED, UpsertVectorsOutput(upserted_count=1))

setattr(upsert_vectors_default_upsert_vectors, '__module__', "dex_connectors.pinecone.pineconemock")

def query_vectors_queried(value: QueryVectorsOutput, failure: Failure | None = None) -> Case[QueryVectorsOutput]:
    return Case.branch_result(QUERIED, value, failure)

setattr(query_vectors_queried, '__module__', "dex_connectors.pinecone.pineconemock")

def query_vectors_provider_rejected(value: QueryVectorsOutput, failure: Failure | None = None) -> Case[QueryVectorsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(query_vectors_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def query_vectors_invalid_response(value: QueryVectorsOutput, failure: Failure | None = None) -> Case[QueryVectorsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(query_vectors_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def query_vectors_defect(value: QueryVectorsOutput, failure: Failure | None = None) -> Case[QueryVectorsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(query_vectors_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def query_vectors_retry(failure: Failure, after_seconds: float = 0) -> Case[QueryVectorsOutput]:
    return Case.retry(failure, after_seconds)

setattr(query_vectors_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def query_vectors_default_query_vectors() -> Case[QueryVectorsOutput]:
    return Case.branch_result(QUERIED, QueryVectorsOutput(data={'matches': [{'id': 'vec-meridian', 'score': 0.98}], 'namespace': 'example'}))

setattr(query_vectors_default_query_vectors, '__module__', "dex_connectors.pinecone.pineconemock")

def fetch_vectors_fetched(value: FetchedVectors, failure: Failure | None = None) -> Case[FetchedVectors]:
    return Case.branch_result(FETCHED, value, failure)

setattr(fetch_vectors_fetched, '__module__', "dex_connectors.pinecone.pineconemock")

def fetch_vectors_provider_rejected(value: FetchedVectors, failure: Failure | None = None) -> Case[FetchedVectors]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(fetch_vectors_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def fetch_vectors_invalid_response(value: FetchedVectors, failure: Failure | None = None) -> Case[FetchedVectors]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(fetch_vectors_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def fetch_vectors_defect(value: FetchedVectors, failure: Failure | None = None) -> Case[FetchedVectors]:
    return Case.branch_result(DEFECT, value, failure)

setattr(fetch_vectors_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def fetch_vectors_retry(failure: Failure, after_seconds: float = 0) -> Case[FetchedVectors]:
    return Case.retry(failure, after_seconds)

setattr(fetch_vectors_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def fetch_vectors_default_fetch() -> Case[FetchedVectors]:
    return Case.branch_result(FETCHED, FetchedVectors(namespace='example', vectors=(FetchedVector(id='vec-meridian', values=(0.1, 0.2)),)))

setattr(fetch_vectors_default_fetch, '__module__', "dex_connectors.pinecone.pineconemock")

def list_vector_ids_listed(value: VectorIDPage, failure: Failure | None = None) -> Case[VectorIDPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_vector_ids_listed, '__module__', "dex_connectors.pinecone.pineconemock")

def list_vector_ids_provider_rejected(value: VectorIDPage, failure: Failure | None = None) -> Case[VectorIDPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_vector_ids_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def list_vector_ids_invalid_response(value: VectorIDPage, failure: Failure | None = None) -> Case[VectorIDPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_vector_ids_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def list_vector_ids_defect(value: VectorIDPage, failure: Failure | None = None) -> Case[VectorIDPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_vector_ids_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def list_vector_ids_retry(failure: Failure, after_seconds: float = 0) -> Case[VectorIDPage]:
    return Case.retry(failure, after_seconds)

setattr(list_vector_ids_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def list_vector_ids_default_list() -> Case[VectorIDPage]:
    return Case.branch_result(LISTED, VectorIDPage(ids=('vec-meridian',), next_token=''))

setattr(list_vector_ids_default_list, '__module__', "dex_connectors.pinecone.pineconemock")

def describe_index_stats_described(value: IndexStats, failure: Failure | None = None) -> Case[IndexStats]:
    return Case.branch_result(DESCRIBED, value, failure)

setattr(describe_index_stats_described, '__module__', "dex_connectors.pinecone.pineconemock")

def describe_index_stats_provider_rejected(value: IndexStats, failure: Failure | None = None) -> Case[IndexStats]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(describe_index_stats_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def describe_index_stats_invalid_response(value: IndexStats, failure: Failure | None = None) -> Case[IndexStats]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(describe_index_stats_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def describe_index_stats_defect(value: IndexStats, failure: Failure | None = None) -> Case[IndexStats]:
    return Case.branch_result(DEFECT, value, failure)

setattr(describe_index_stats_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def describe_index_stats_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexStats]:
    return Case.retry(failure, after_seconds)

setattr(describe_index_stats_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def describe_index_stats_default_stats() -> Case[IndexStats]:
    return Case.branch_result(DESCRIBED, IndexStats(dimension=2, total_vector_count=1))

setattr(describe_index_stats_default_stats, '__module__', "dex_connectors.pinecone.pineconemock")

def update_vector_updated(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_vector_updated, '__module__', "dex_connectors.pinecone.pineconemock")

def update_vector_provider_rejected(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_vector_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def update_vector_invalid_response(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_vector_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def update_vector_defect(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_vector_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def update_vector_retry(failure: Failure, after_seconds: float = 0) -> Case[VectorAction]:
    return Case.retry(failure, after_seconds)

setattr(update_vector_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def update_vector_default_update() -> Case[VectorAction]:
    return Case.branch_result(UPDATED, VectorAction(namespace='example', ids=('vec-meridian',)))

setattr(update_vector_default_update, '__module__', "dex_connectors.pinecone.pineconemock")

def delete_vectors_deleted(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_vectors_deleted, '__module__', "dex_connectors.pinecone.pineconemock")

def delete_vectors_provider_rejected(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_vectors_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def delete_vectors_invalid_response(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_vectors_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def delete_vectors_defect(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_vectors_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def delete_vectors_retry(failure: Failure, after_seconds: float = 0) -> Case[VectorAction]:
    return Case.retry(failure, after_seconds)

setattr(delete_vectors_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def delete_vectors_default_delete() -> Case[VectorAction]:
    return Case.branch_result(DELETED, VectorAction(namespace='example', ids=('vec-meridian',)))

setattr(delete_vectors_default_delete, '__module__', "dex_connectors.pinecone.pineconemock")

def clear_namespace_cleared(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(CLEARED, value, failure)

setattr(clear_namespace_cleared, '__module__', "dex_connectors.pinecone.pineconemock")

def clear_namespace_provider_rejected(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(clear_namespace_provider_rejected, '__module__', "dex_connectors.pinecone.pineconemock")

def clear_namespace_invalid_response(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(clear_namespace_invalid_response, '__module__', "dex_connectors.pinecone.pineconemock")

def clear_namespace_defect(value: VectorAction, failure: Failure | None = None) -> Case[VectorAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(clear_namespace_defect, '__module__', "dex_connectors.pinecone.pineconemock")

def clear_namespace_retry(failure: Failure, after_seconds: float = 0) -> Case[VectorAction]:
    return Case.retry(failure, after_seconds)

setattr(clear_namespace_retry, '__module__', "dex_connectors.pinecone.pineconemock")

def clear_namespace_default_clear() -> Case[VectorAction]:
    return Case.branch_result(CLEARED, VectorAction(namespace='example'))

setattr(clear_namespace_default_clear, '__module__', "dex_connectors.pinecone.pineconemock")


class Mock:

    def __init__(self, connection_name: str = "pinecone") -> None:
        self.upsert_vectors_script: Mutation[UpsertVectorsInput, UpsertVectorsOutput] = Mutation(UPSERT_VECTORS_DEFINITION)
        self.upsert_vectors_script.default(upsert_vectors_default_upsert_vectors())
        self.query_vectors_script: Query[QueryVectorsInput, QueryVectorsOutput] = Query(QUERY_VECTORS_DEFINITION)
        self.query_vectors_script.default(query_vectors_default_query_vectors())
        self.fetch_vectors_script: Query[FetchVectorsInput, FetchedVectors] = Query(FETCH_VECTORS_DEFINITION)
        self.fetch_vectors_script.default(fetch_vectors_default_fetch())
        self.list_vector_ids_script: Query[ListVectorIDsInput, VectorIDPage] = Query(LIST_VECTOR_IDS_DEFINITION)
        self.list_vector_ids_script.default(list_vector_ids_default_list())
        self.describe_index_stats_script: Query[DescribeIndexStatsInput, IndexStats] = Query(DESCRIBE_INDEX_STATS_DEFINITION)
        self.describe_index_stats_script.default(describe_index_stats_default_stats())
        self.update_vector_script: Mutation[UpdateVectorInput, VectorAction] = Mutation(UPDATE_VECTOR_DEFINITION)
        self.update_vector_script.default(update_vector_default_update())
        self.delete_vectors_script: Mutation[DeleteVectorsInput, VectorAction] = Mutation(DELETE_VECTORS_DEFINITION)
        self.delete_vectors_script.default(delete_vectors_default_delete())
        self.clear_namespace_script: Mutation[ClearNamespaceInput, VectorAction] = Mutation(CLEAR_NAMESPACE_DEFINITION)
        self.clear_namespace_script.default(clear_namespace_default_clear())
        self._connection = new_connection_with_operations(
            upsert_vectors=self.upsert_vectors_script,
            query_vectors=self.query_vectors_script,
            fetch_vectors=self.fetch_vectors_script,
            list_vector_ids=self.list_vector_ids_script,
            describe_index_stats=self.describe_index_stats_script,
            update_vector=self.update_vector_script,
            delete_vectors=self.delete_vectors_script,
            clear_namespace=self.clear_namespace_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.pinecone.pineconemock")

__all__ = [
    "Mock",
    "upsert_vectors_upserted",
    "upsert_vectors_provider_rejected",
    "upsert_vectors_invalid_response",
    "upsert_vectors_defect",
    "upsert_vectors_retry",
    "upsert_vectors_default_upsert_vectors",
    "query_vectors_queried",
    "query_vectors_provider_rejected",
    "query_vectors_invalid_response",
    "query_vectors_defect",
    "query_vectors_retry",
    "query_vectors_default_query_vectors",
    "fetch_vectors_fetched",
    "fetch_vectors_provider_rejected",
    "fetch_vectors_invalid_response",
    "fetch_vectors_defect",
    "fetch_vectors_retry",
    "fetch_vectors_default_fetch",
    "list_vector_ids_listed",
    "list_vector_ids_provider_rejected",
    "list_vector_ids_invalid_response",
    "list_vector_ids_defect",
    "list_vector_ids_retry",
    "list_vector_ids_default_list",
    "describe_index_stats_described",
    "describe_index_stats_provider_rejected",
    "describe_index_stats_invalid_response",
    "describe_index_stats_defect",
    "describe_index_stats_retry",
    "describe_index_stats_default_stats",
    "update_vector_updated",
    "update_vector_provider_rejected",
    "update_vector_invalid_response",
    "update_vector_defect",
    "update_vector_retry",
    "update_vector_default_update",
    "delete_vectors_deleted",
    "delete_vectors_provider_rejected",
    "delete_vectors_invalid_response",
    "delete_vectors_defect",
    "delete_vectors_retry",
    "delete_vectors_default_delete",
    "clear_namespace_cleared",
    "clear_namespace_provider_rejected",
    "clear_namespace_invalid_response",
    "clear_namespace_defect",
    "clear_namespace_retry",
    "clear_namespace_default_clear",
]
