# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import DocumentDetails, DocumentMetadata, DocumentsPage, GetDocumentInput, ListDocumentsInput, SearchDocumentsInput
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_DOCUMENT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DOCUMENTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCH_DOCUMENTS_DEFINITION

def list_documents_listed(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_documents_listed, '__module__', "dex_connectors.lucid.lucidmock")

def list_documents_provider_rejected(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_documents_provider_rejected, '__module__', "dex_connectors.lucid.lucidmock")

def list_documents_invalid_response(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_documents_invalid_response, '__module__', "dex_connectors.lucid.lucidmock")

def list_documents_defect(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_documents_defect, '__module__', "dex_connectors.lucid.lucidmock")

def list_documents_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_documents_retry, '__module__', "dex_connectors.lucid.lucidmock")

def list_documents_listed_default() -> Case[DocumentsPage]:
    return Case.branch_result(LISTED, DocumentsPage(documents=(DocumentMetadata(id='110808fd-4553-4316-bccf-4f25ff59a532', title='Example document'),), next_page_token=''))

setattr(list_documents_listed_default, '__module__', "dex_connectors.lucid.lucidmock")

def get_document_found(value: DocumentDetails, failure: Failure | None = None) -> Case[DocumentDetails]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_document_found, '__module__', "dex_connectors.lucid.lucidmock")

def get_document_not_found(value: DocumentDetails, failure: Failure | None = None) -> Case[DocumentDetails]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_document_not_found, '__module__', "dex_connectors.lucid.lucidmock")

def get_document_provider_rejected(value: DocumentDetails, failure: Failure | None = None) -> Case[DocumentDetails]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_document_provider_rejected, '__module__', "dex_connectors.lucid.lucidmock")

def get_document_invalid_response(value: DocumentDetails, failure: Failure | None = None) -> Case[DocumentDetails]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_document_invalid_response, '__module__', "dex_connectors.lucid.lucidmock")

def get_document_defect(value: DocumentDetails, failure: Failure | None = None) -> Case[DocumentDetails]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_document_defect, '__module__', "dex_connectors.lucid.lucidmock")

def get_document_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentDetails]:
    return Case.retry(failure, after_seconds)

setattr(get_document_retry, '__module__', "dex_connectors.lucid.lucidmock")

def get_document_found_default() -> Case[DocumentDetails]:
    return Case.branch_result(FOUND, DocumentDetails(id='110808fd-4553-4316-bccf-4f25ff59a532', title='Example document', product='lucidchart', version=2, page_count=1, can_edit=False))

setattr(get_document_found_default, '__module__', "dex_connectors.lucid.lucidmock")

def search_documents_listed(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_documents_listed, '__module__', "dex_connectors.lucid.lucidmock")

def search_documents_provider_rejected(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_documents_provider_rejected, '__module__', "dex_connectors.lucid.lucidmock")

def search_documents_invalid_response(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_documents_invalid_response, '__module__', "dex_connectors.lucid.lucidmock")

def search_documents_defect(value: DocumentsPage, failure: Failure | None = None) -> Case[DocumentsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_documents_defect, '__module__', "dex_connectors.lucid.lucidmock")

def search_documents_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentsPage]:
    return Case.retry(failure, after_seconds)

setattr(search_documents_retry, '__module__', "dex_connectors.lucid.lucidmock")

def search_documents_listed_default() -> Case[DocumentsPage]:
    return Case.branch_result(LISTED, DocumentsPage(documents=(DocumentMetadata(id='110808fd-4553-4316-bccf-4f25ff59a532', title='Example document'),), next_page_token=''))

setattr(search_documents_listed_default, '__module__', "dex_connectors.lucid.lucidmock")


class Mock:

    def __init__(self, connection_name: str = "lucid") -> None:
        self.list_documents_script: Query[ListDocumentsInput, DocumentsPage] = Query(LIST_DOCUMENTS_DEFINITION)
        self.list_documents_script.default(list_documents_listed_default())
        self.get_document_script: Query[GetDocumentInput, DocumentDetails] = Query(GET_DOCUMENT_DEFINITION)
        self.get_document_script.default(get_document_found_default())
        self.search_documents_script: Query[SearchDocumentsInput, DocumentsPage] = Query(SEARCH_DOCUMENTS_DEFINITION)
        self.search_documents_script.default(search_documents_listed_default())
        self._connection = new_connection_with_operations(
            list_documents=self.list_documents_script,
            get_document=self.get_document_script,
            search_documents=self.search_documents_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.lucid.lucidmock")

__all__ = [
    "Mock",
    "list_documents_listed",
    "list_documents_provider_rejected",
    "list_documents_invalid_response",
    "list_documents_defect",
    "list_documents_retry",
    "list_documents_listed_default",
    "get_document_found",
    "get_document_not_found",
    "get_document_provider_rejected",
    "get_document_invalid_response",
    "get_document_defect",
    "get_document_retry",
    "get_document_found_default",
    "search_documents_listed",
    "search_documents_provider_rejected",
    "search_documents_invalid_response",
    "search_documents_defect",
    "search_documents_retry",
    "search_documents_listed_default",
]
