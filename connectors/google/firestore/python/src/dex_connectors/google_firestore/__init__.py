# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Firestore operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .documents import (
    CreateDocumentOperation,
    DeleteDocumentOperation,
    GetDocumentOperation,
    ListDocumentDetailsOperation,
    ListRootCollectionsOperation,
    PutDocumentOperation,
    RunDocumentQueryOperation,
)
from .models import (
    CollectionsPage,
    Document,
    DocumentDetailsPage,
    DocumentsPage,
    FirestoreDocument,
    GetDocumentInput,
    ListDocumentsInput,
    ListRootCollectionsInput,
    QueriedDocuments,
    RunDocumentQueryInput,
    WriteDocumentInput,
)
from .operations import ListDocumentsOperation
from .steps import (
    new_create_document_step,
    new_delete_document_step,
    new_get_document_step,
    new_list_document_details_step,
    new_list_documents_step,
    new_list_root_collections_step,
    new_put_document_step,
    new_run_document_query_step,
)

__all__ = [
    "CollectionsPage",
    "DocumentDetailsPage",
    "FirestoreDocument",
    "GetDocumentInput",
    "ListRootCollectionsInput",
    "QueriedDocuments",
    "RunDocumentQueryInput",
    "WriteDocumentInput",
    "GetDocumentOperation",
    "ListDocumentDetailsOperation",
    "CreateDocumentOperation",
    "PutDocumentOperation",
    "DeleteDocumentOperation",
    "RunDocumentQueryOperation",
    "ListRootCollectionsOperation",
    "new_get_document_step",
    "new_list_document_details_step",
    "new_create_document_step",
    "new_put_document_step",
    "new_delete_document_step",
    "new_run_document_query_step",
    "new_list_root_collections_step",
    "Document",
    "DocumentsPage",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "ListDocumentsInput",
    "ListDocumentsOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_list_documents_step",
    "new_project_connection",
]
