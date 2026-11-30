# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateDocumentInput, DeleteDocumentInput, DeletedDocument, GetDocumentInput, IndexDetails, IndexDocumentInput, IndexList, IndexNameInput, IndexResult, IndexedDocument, ListIndicesInput, RetrievedDocument, SearchDocumentsInput, SearchHit, SearchPage, UpdateDocumentInput
from .definitions import CONNECTOR_ID, ABSENT, CREATED, CREATE_DOCUMENT_DEFINITION, CREATE_INDEX_DEFINITION, DEFECT, DELETE_DOCUMENT_DEFINITION, DELETE_INDEX_DEFINITION, FOUND, GET_DOCUMENT_DEFINITION, GET_INDEX_DEFINITION, INDEXED, INDEX_DOCUMENT_DEFINITION, INDEX_NOT_FOUND, INVALID_RESPONSE, LIST_INDICES_DEFINITION, NOT_FOUND, PRESENT, PROVIDER_REJECTED, SEARCH_DOCUMENTS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_DOCUMENT_DEFINITION

def create_index_present(value: IndexResult, failure: Failure | None = None) -> Case[IndexResult]:
    return Case.branch_result(PRESENT, value, failure)

setattr(create_index_present, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_index_provider_rejected(value: IndexResult, failure: Failure | None = None) -> Case[IndexResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_index_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_index_defect(value: IndexResult, failure: Failure | None = None) -> Case[IndexResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_index_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_index_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexResult]:
    return Case.retry(failure, after_seconds)

setattr(create_index_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_index_created_products() -> Case[IndexResult]:
    return Case.branch_result(PRESENT, IndexResult(index='products'))

setattr(create_index_created_products, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_index_absent(value: IndexResult, failure: Failure | None = None) -> Case[IndexResult]:
    return Case.branch_result(ABSENT, value, failure)

setattr(delete_index_absent, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_index_provider_rejected(value: IndexResult, failure: Failure | None = None) -> Case[IndexResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_index_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_index_defect(value: IndexResult, failure: Failure | None = None) -> Case[IndexResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_index_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_index_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_index_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_index_deleted_products() -> Case[IndexResult]:
    return Case.branch_result(ABSENT, IndexResult(index='products'))

setattr(delete_index_deleted_products, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_index_found(value: IndexDetails, failure: Failure | None = None) -> Case[IndexDetails]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_index_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_index_not_found(value: IndexDetails, failure: Failure | None = None) -> Case[IndexDetails]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_index_not_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_index_provider_rejected(value: IndexDetails, failure: Failure | None = None) -> Case[IndexDetails]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_index_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_index_invalid_response(value: IndexDetails, failure: Failure | None = None) -> Case[IndexDetails]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_index_invalid_response, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_index_defect(value: IndexDetails, failure: Failure | None = None) -> Case[IndexDetails]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_index_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_index_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexDetails]:
    return Case.retry(failure, after_seconds)

setattr(get_index_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_index_products_index() -> Case[IndexDetails]:
    return Case.branch_result(FOUND, IndexDetails(index='products', metadata={'settings': {}, 'mappings': {}, 'aliases': {}}))

setattr(get_index_products_index, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def list_indices_found(value: IndexList, failure: Failure | None = None) -> Case[IndexList]:
    return Case.branch_result(FOUND, value, failure)

setattr(list_indices_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def list_indices_provider_rejected(value: IndexList, failure: Failure | None = None) -> Case[IndexList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_indices_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def list_indices_invalid_response(value: IndexList, failure: Failure | None = None) -> Case[IndexList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_indices_invalid_response, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def list_indices_defect(value: IndexList, failure: Failure | None = None) -> Case[IndexList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_indices_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def list_indices_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexList]:
    return Case.retry(failure, after_seconds)

setattr(list_indices_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def list_indices_product_indices() -> Case[IndexList]:
    return Case.branch_result(FOUND, IndexList(indices=(IndexDetails(index='products', metadata={'settings': {}, 'mappings': {}, 'aliases': {}}),)))

setattr(list_indices_product_indices, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_document_found(value: RetrievedDocument, failure: Failure | None = None) -> Case[RetrievedDocument]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_document_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_document_not_found(value: RetrievedDocument, failure: Failure | None = None) -> Case[RetrievedDocument]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_document_not_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_document_provider_rejected(value: RetrievedDocument, failure: Failure | None = None) -> Case[RetrievedDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_document_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_document_invalid_response(value: RetrievedDocument, failure: Failure | None = None) -> Case[RetrievedDocument]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_document_invalid_response, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_document_defect(value: RetrievedDocument, failure: Failure | None = None) -> Case[RetrievedDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_document_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_document_retry(failure: Failure, after_seconds: float = 0) -> Case[RetrievedDocument]:
    return Case.retry(failure, after_seconds)

setattr(get_document_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def get_document_retrieved_product() -> Case[RetrievedDocument]:
    return Case.branch_result(FOUND, RetrievedDocument(index='products', id='sku-42', source={'title': 'Meridian', 'category': 'release'}))

setattr(get_document_retrieved_product, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def index_document_indexed(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(INDEXED, value, failure)

setattr(index_document_indexed, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def index_document_provider_rejected(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(index_document_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def index_document_defect(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(index_document_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def index_document_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexedDocument]:
    return Case.retry(failure, after_seconds)

setattr(index_document_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def index_document_indexed_product() -> Case[IndexedDocument]:
    return Case.branch_result(INDEXED, IndexedDocument(index='products', id='sku-42'))

setattr(index_document_indexed_product, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_document_created(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_document_created, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_document_provider_rejected(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_document_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_document_uncertain(value: IndexedDocument, failure: Failure) -> Case[IndexedDocument]:
    return Case.uncertain(value, failure)

setattr(create_document_uncertain, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_document_defect(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_document_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_document_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexedDocument]:
    return Case.retry(failure, after_seconds)

setattr(create_document_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def create_document_created_product() -> Case[IndexedDocument]:
    return Case.branch_result(CREATED, IndexedDocument(index='products', id='generated-42'))

setattr(create_document_created_product, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def update_document_updated(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_document_updated, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def update_document_not_found(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_document_not_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def update_document_provider_rejected(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_document_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def update_document_defect(value: IndexedDocument, failure: Failure | None = None) -> Case[IndexedDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_document_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def update_document_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexedDocument]:
    return Case.retry(failure, after_seconds)

setattr(update_document_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def update_document_updated_product() -> Case[IndexedDocument]:
    return Case.branch_result(UPDATED, IndexedDocument(index='products', id='sku-42'))

setattr(update_document_updated_product, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_document_absent(value: DeletedDocument, failure: Failure | None = None) -> Case[DeletedDocument]:
    return Case.branch_result(ABSENT, value, failure)

setattr(delete_document_absent, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_document_index_not_found(value: DeletedDocument, failure: Failure | None = None) -> Case[DeletedDocument]:
    return Case.branch_result(INDEX_NOT_FOUND, value, failure)

setattr(delete_document_index_not_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_document_provider_rejected(value: DeletedDocument, failure: Failure | None = None) -> Case[DeletedDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_document_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_document_defect(value: DeletedDocument, failure: Failure | None = None) -> Case[DeletedDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_document_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_document_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedDocument]:
    return Case.retry(failure, after_seconds)

setattr(delete_document_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def delete_document_deleted_product() -> Case[DeletedDocument]:
    return Case.branch_result(ABSENT, DeletedDocument(index='products', id='sku-42', was_deleted=True))

setattr(delete_document_deleted_product, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def search_documents_found(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_documents_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def search_documents_index_not_found(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(INDEX_NOT_FOUND, value, failure)

setattr(search_documents_index_not_found, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def search_documents_provider_rejected(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_documents_provider_rejected, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def search_documents_invalid_response(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_documents_invalid_response, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def search_documents_defect(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_documents_defect, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def search_documents_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchPage]:
    return Case.retry(failure, after_seconds)

setattr(search_documents_retry, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

def search_documents_matching_document() -> Case[SearchPage]:
    return Case.branch_result(FOUND, SearchPage(total=1, relation='eq', hits=(SearchHit(index='products', id='sku-42', score=1.25, source={'title': 'Meridian', 'category': 'release'}),)))

setattr(search_documents_matching_document, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")


class Mock:

    def __init__(self, connection_name: str = "elasticsearch") -> None:
        self.create_index_script: Mutation[IndexNameInput, IndexResult] = Mutation(CREATE_INDEX_DEFINITION)
        self.create_index_script.default(create_index_created_products())
        self.delete_index_script: Mutation[IndexNameInput, IndexResult] = Mutation(DELETE_INDEX_DEFINITION)
        self.delete_index_script.default(delete_index_deleted_products())
        self.get_index_script: Query[IndexNameInput, IndexDetails] = Query(GET_INDEX_DEFINITION)
        self.get_index_script.default(get_index_products_index())
        self.list_indices_script: Query[ListIndicesInput, IndexList] = Query(LIST_INDICES_DEFINITION)
        self.list_indices_script.default(list_indices_product_indices())
        self.get_document_script: Query[GetDocumentInput, RetrievedDocument] = Query(GET_DOCUMENT_DEFINITION)
        self.get_document_script.default(get_document_retrieved_product())
        self.index_document_script: Mutation[IndexDocumentInput, IndexedDocument] = Mutation(INDEX_DOCUMENT_DEFINITION)
        self.index_document_script.default(index_document_indexed_product())
        self.create_document_script: Mutation[CreateDocumentInput, IndexedDocument] = Mutation(CREATE_DOCUMENT_DEFINITION)
        self.create_document_script.default(create_document_created_product())
        self.update_document_script: Mutation[UpdateDocumentInput, IndexedDocument] = Mutation(UPDATE_DOCUMENT_DEFINITION)
        self.update_document_script.default(update_document_updated_product())
        self.delete_document_script: Mutation[DeleteDocumentInput, DeletedDocument] = Mutation(DELETE_DOCUMENT_DEFINITION)
        self.delete_document_script.default(delete_document_deleted_product())
        self.search_documents_script: Query[SearchDocumentsInput, SearchPage] = Query(SEARCH_DOCUMENTS_DEFINITION)
        self.search_documents_script.default(search_documents_matching_document())
        self._connection = new_connection_with_operations(
            create_index=self.create_index_script,
            delete_index=self.delete_index_script,
            get_index=self.get_index_script,
            list_indices=self.list_indices_script,
            get_document=self.get_document_script,
            index_document=self.index_document_script,
            create_document=self.create_document_script,
            update_document=self.update_document_script,
            delete_document=self.delete_document_script,
            search_documents=self.search_documents_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.elastic_elasticsearch.elasticsearchmock")

__all__ = [
    "Mock",
    "create_index_present",
    "create_index_provider_rejected",
    "create_index_defect",
    "create_index_retry",
    "create_index_created_products",
    "delete_index_absent",
    "delete_index_provider_rejected",
    "delete_index_defect",
    "delete_index_retry",
    "delete_index_deleted_products",
    "get_index_found",
    "get_index_not_found",
    "get_index_provider_rejected",
    "get_index_invalid_response",
    "get_index_defect",
    "get_index_retry",
    "get_index_products_index",
    "list_indices_found",
    "list_indices_provider_rejected",
    "list_indices_invalid_response",
    "list_indices_defect",
    "list_indices_retry",
    "list_indices_product_indices",
    "get_document_found",
    "get_document_not_found",
    "get_document_provider_rejected",
    "get_document_invalid_response",
    "get_document_defect",
    "get_document_retry",
    "get_document_retrieved_product",
    "index_document_indexed",
    "index_document_provider_rejected",
    "index_document_defect",
    "index_document_retry",
    "index_document_indexed_product",
    "create_document_created",
    "create_document_provider_rejected",
    "create_document_uncertain",
    "create_document_defect",
    "create_document_retry",
    "create_document_created_product",
    "update_document_updated",
    "update_document_not_found",
    "update_document_provider_rejected",
    "update_document_defect",
    "update_document_retry",
    "update_document_updated_product",
    "delete_document_absent",
    "delete_document_index_not_found",
    "delete_document_provider_rejected",
    "delete_document_defect",
    "delete_document_retry",
    "delete_document_deleted_product",
    "search_documents_found",
    "search_documents_index_not_found",
    "search_documents_provider_rejected",
    "search_documents_invalid_response",
    "search_documents_defect",
    "search_documents_retry",
    "search_documents_matching_document",
]
