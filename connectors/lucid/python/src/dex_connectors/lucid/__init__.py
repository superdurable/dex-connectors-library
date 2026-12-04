# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Lucid document Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    GetDocumentOperation,
    ListDocumentsOperation,
    SearchDocumentsOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    DocumentDetails,
    DocumentMetadata,
    DocumentsPage,
    GetDocumentInput,
    ListDocumentsInput,
    SearchDocumentsInput,
)
from .steps import new_get_document_step, new_list_documents_step, new_search_documents_step

__all__ = [
    "DocumentDetails",
    "GetDocumentInput",
    "SearchDocumentsInput",
    "GetDocumentOperation",
    "SearchDocumentsOperation",
    "new_get_document_step",
    "new_search_documents_step",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "DocumentMetadata",
    "DocumentsPage",
    "ListDocumentsInput",
    "ListDocumentsOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_list_documents_step",
    "new_project_connection",
]
