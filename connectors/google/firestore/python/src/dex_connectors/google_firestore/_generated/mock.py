# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CollectionsPage, Document, DocumentDetailsPage, DocumentsPage, FirestoreDocument, GetDocumentInput, ListDocumentsInput, ListRootCollectionsInput, QueriedDocuments, RunDocumentQueryInput, WriteDocumentInput
from .definitions import CONNECTOR_ID, ALREADY_EXISTS, CREATED, CREATE_DOCUMENT_DEFINITION, DEFECT, DELETED, DELETE_DOCUMENT_DEFINITION, FOUND, GET_DOCUMENT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DOCUMENTS_DEFINITION, LIST_DOCUMENT_DETAILS_DEFINITION, LIST_ROOT_COLLECTIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PUT_DOCUMENT_DEFINITION, QUERIED, RUN_DOCUMENT_QUERY_DEFINITION, UNCERTAIN, WRITTEN

def list_document_details_listed(value: DocumentDetailsPage, failure: Failure | None = None) -> Case[DocumentDetailsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_document_details_listed, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_document_details_provider_rejected(value: DocumentDetailsPage, failure: Failure | None = None) -> Case[DocumentDetailsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_document_details_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_document_details_invalid_response(value: DocumentDetailsPage, failure: Failure | None = None) -> Case[DocumentDetailsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_document_details_invalid_response, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_document_details_defect(value: DocumentDetailsPage, failure: Failure | None = None) -> Case[DocumentDetailsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_document_details_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_document_details_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentDetailsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_document_details_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_document_details_listed_default() -> Case[DocumentDetailsPage]:
    return Case.branch_result(LISTED, DocumentDetailsPage(documents=(FirestoreDocument(name='projects/sample-project/databases/(default)/documents/events/sample-event', fields_json='{"title":{"stringValue":"Hello"}}'),), next_page_token=''))

setattr(list_document_details_listed_default, '__module__', "dex_connectors.google_firestore.firestoremock")

def get_document_found(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_document_found, '__module__', "dex_connectors.google_firestore.firestoremock")

def get_document_not_found(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_document_not_found, '__module__', "dex_connectors.google_firestore.firestoremock")

def get_document_provider_rejected(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_document_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def get_document_invalid_response(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_document_invalid_response, '__module__', "dex_connectors.google_firestore.firestoremock")

def get_document_defect(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_document_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def get_document_retry(failure: Failure, after_seconds: float = 0) -> Case[FirestoreDocument]:
    return Case.retry(failure, after_seconds)

setattr(get_document_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def get_document_found_default() -> Case[FirestoreDocument]:
    return Case.branch_result(FOUND, FirestoreDocument(name='projects/sample-project/databases/(default)/documents/events/sample-event', fields_json='{"title":{"stringValue":"Hello"}}'))

setattr(get_document_found_default, '__module__', "dex_connectors.google_firestore.firestoremock")

def create_document_created(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_document_created, '__module__', "dex_connectors.google_firestore.firestoremock")

def create_document_already_exists(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_document_already_exists, '__module__', "dex_connectors.google_firestore.firestoremock")

def create_document_provider_rejected(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_document_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def create_document_uncertain(value: FirestoreDocument, failure: Failure) -> Case[FirestoreDocument]:
    return Case.uncertain(value, failure)

setattr(create_document_uncertain, '__module__', "dex_connectors.google_firestore.firestoremock")

def create_document_defect(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_document_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def create_document_retry(failure: Failure, after_seconds: float = 0) -> Case[FirestoreDocument]:
    return Case.retry(failure, after_seconds)

setattr(create_document_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def create_document_created_default() -> Case[FirestoreDocument]:
    return Case.branch_result(CREATED, FirestoreDocument(name='projects/sample-project/databases/(default)/documents/events/sample-event', fields_json='{"title":{"stringValue":"Hello"}}'))

setattr(create_document_created_default, '__module__', "dex_connectors.google_firestore.firestoremock")

def put_document_written(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(WRITTEN, value, failure)

setattr(put_document_written, '__module__', "dex_connectors.google_firestore.firestoremock")

def put_document_provider_rejected(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(put_document_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def put_document_invalid_response(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(put_document_invalid_response, '__module__', "dex_connectors.google_firestore.firestoremock")

def put_document_defect(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(put_document_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def put_document_retry(failure: Failure, after_seconds: float = 0) -> Case[FirestoreDocument]:
    return Case.retry(failure, after_seconds)

setattr(put_document_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def put_document_written_default() -> Case[FirestoreDocument]:
    return Case.branch_result(WRITTEN, FirestoreDocument(name='projects/sample-project/databases/(default)/documents/events/sample-event', fields_json='{"title":{"stringValue":"Hello"}}'))

setattr(put_document_written_default, '__module__', "dex_connectors.google_firestore.firestoremock")

def delete_document_deleted(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_document_deleted, '__module__', "dex_connectors.google_firestore.firestoremock")

def delete_document_provider_rejected(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_document_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def delete_document_defect(value: FirestoreDocument, failure: Failure | None = None) -> Case[FirestoreDocument]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_document_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def delete_document_retry(failure: Failure, after_seconds: float = 0) -> Case[FirestoreDocument]:
    return Case.retry(failure, after_seconds)

setattr(delete_document_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def delete_document_deleted_default() -> Case[FirestoreDocument]:
    return Case.branch_result(DELETED, FirestoreDocument(name='projects/sample-project/databases/(default)/documents/events/sample-event'))

setattr(delete_document_deleted_default, '__module__', "dex_connectors.google_firestore.firestoremock")

def run_document_query_queried(value: QueriedDocuments, failure: Failure | None = None) -> Case[QueriedDocuments]:
    return Case.branch_result(QUERIED, value, failure)

setattr(run_document_query_queried, '__module__', "dex_connectors.google_firestore.firestoremock")

def run_document_query_provider_rejected(value: QueriedDocuments, failure: Failure | None = None) -> Case[QueriedDocuments]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(run_document_query_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def run_document_query_invalid_response(value: QueriedDocuments, failure: Failure | None = None) -> Case[QueriedDocuments]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(run_document_query_invalid_response, '__module__', "dex_connectors.google_firestore.firestoremock")

def run_document_query_defect(value: QueriedDocuments, failure: Failure | None = None) -> Case[QueriedDocuments]:
    return Case.branch_result(DEFECT, value, failure)

setattr(run_document_query_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def run_document_query_retry(failure: Failure, after_seconds: float = 0) -> Case[QueriedDocuments]:
    return Case.retry(failure, after_seconds)

setattr(run_document_query_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def run_document_query_queried_default() -> Case[QueriedDocuments]:
    return Case.branch_result(QUERIED, QueriedDocuments(documents=(FirestoreDocument(name='projects/sample-project/databases/(default)/documents/events/sample-event', fields_json='{"title":{"stringValue":"Hello"}}'),)))

setattr(run_document_query_queried_default, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_root_collections_listed(value: CollectionsPage, failure: Failure | None = None) -> Case[CollectionsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_root_collections_listed, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_root_collections_provider_rejected(value: CollectionsPage, failure: Failure | None = None) -> Case[CollectionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_root_collections_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_root_collections_invalid_response(value: CollectionsPage, failure: Failure | None = None) -> Case[CollectionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_root_collections_invalid_response, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_root_collections_defect(value: CollectionsPage, failure: Failure | None = None) -> Case[CollectionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_root_collections_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_root_collections_retry(failure: Failure, after_seconds: float = 0) -> Case[CollectionsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_root_collections_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_root_collections_listed_default() -> Case[CollectionsPage]:
    return Case.branch_result(LISTED, CollectionsPage(collection_ids=('events',), next_page_token=''))

setattr(list_root_collections_listed_default, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_documents_listed(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_documents_listed, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_documents_provider_rejected(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_documents_provider_rejected, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_documents_invalid_response(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_documents_invalid_response, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_documents_defect(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_documents_defect, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_documents_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_documents_retry, '__module__', "dex_connectors.google_firestore.firestoremock")

def list_documents_listed_default() -> Case[DocumentsPage]:
    return Case.branch_result(LISTED, DocumentsPage(documents=(Document(name='projects/sample-project/databases/(default)/documents/events/sample-event'),), next_page_token=''))

setattr(list_documents_listed_default, '__module__', "dex_connectors.google_firestore.firestoremock")


class Mock:

    def __init__(self, connection_name: str = "google-firestore") -> None:
        self.list_document_details_script: Query[ListDocumentsInput, DocumentDetailsPage] = Query(LIST_DOCUMENT_DETAILS_DEFINITION)
        self.list_document_details_script.default(list_document_details_listed_default())
        self.get_document_script: Query[GetDocumentInput, FirestoreDocument] = Query(GET_DOCUMENT_DEFINITION)
        self.get_document_script.default(get_document_found_default())
        self.create_document_script: Mutation[WriteDocumentInput, FirestoreDocument] = Mutation(CREATE_DOCUMENT_DEFINITION)
        self.create_document_script.default(create_document_created_default())
        self.put_document_script: Mutation[WriteDocumentInput, FirestoreDocument] = Mutation(PUT_DOCUMENT_DEFINITION)
        self.put_document_script.default(put_document_written_default())
        self.delete_document_script: Mutation[GetDocumentInput, FirestoreDocument] = Mutation(DELETE_DOCUMENT_DEFINITION)
        self.delete_document_script.default(delete_document_deleted_default())
        self.run_document_query_script: Query[RunDocumentQueryInput, QueriedDocuments] = Query(RUN_DOCUMENT_QUERY_DEFINITION)
        self.run_document_query_script.default(run_document_query_queried_default())
        self.list_root_collections_script: Query[ListRootCollectionsInput, CollectionsPage] = Query(LIST_ROOT_COLLECTIONS_DEFINITION)
        self.list_root_collections_script.default(list_root_collections_listed_default())
        self.list_documents_script: Query[ListDocumentsInput, DocumentsPage] = Query(LIST_DOCUMENTS_DEFINITION)
        self.list_documents_script.default(list_documents_listed_default())
        self._connection = new_connection_with_operations(
            list_document_details=self.list_document_details_script,
            get_document=self.get_document_script,
            create_document=self.create_document_script,
            put_document=self.put_document_script,
            delete_document=self.delete_document_script,
            run_document_query=self.run_document_query_script,
            list_root_collections=self.list_root_collections_script,
            list_documents=self.list_documents_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_firestore.firestoremock")

__all__ = [
    "Mock",
    "list_document_details_listed",
    "list_document_details_provider_rejected",
    "list_document_details_invalid_response",
    "list_document_details_defect",
    "list_document_details_retry",
    "list_document_details_listed_default",
    "get_document_found",
    "get_document_not_found",
    "get_document_provider_rejected",
    "get_document_invalid_response",
    "get_document_defect",
    "get_document_retry",
    "get_document_found_default",
    "create_document_created",
    "create_document_already_exists",
    "create_document_provider_rejected",
    "create_document_uncertain",
    "create_document_defect",
    "create_document_retry",
    "create_document_created_default",
    "put_document_written",
    "put_document_provider_rejected",
    "put_document_invalid_response",
    "put_document_defect",
    "put_document_retry",
    "put_document_written_default",
    "delete_document_deleted",
    "delete_document_provider_rejected",
    "delete_document_defect",
    "delete_document_retry",
    "delete_document_deleted_default",
    "run_document_query_queried",
    "run_document_query_provider_rejected",
    "run_document_query_invalid_response",
    "run_document_query_defect",
    "run_document_query_retry",
    "run_document_query_queried_default",
    "list_root_collections_listed",
    "list_root_collections_provider_rejected",
    "list_root_collections_invalid_response",
    "list_root_collections_defect",
    "list_root_collections_retry",
    "list_root_collections_listed_default",
    "list_documents_listed",
    "list_documents_provider_rejected",
    "list_documents_invalid_response",
    "list_documents_defect",
    "list_documents_retry",
    "list_documents_listed_default",
]
