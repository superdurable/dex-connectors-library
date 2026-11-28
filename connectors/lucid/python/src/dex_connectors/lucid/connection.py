# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bind Lucid queries and project credentials to a static connection."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated.connection import Connection as _ProjectBinding
from ._generated.connection import new_project_connection as _load_project_connection
from ._generated.definitions import (
    GET_DOCUMENT_DEFINITION,
    LIST_DOCUMENTS_DEFINITION,
    SEARCH_DOCUMENTS_DEFINITION,
)
from .client import Client
from .models import DocumentDetails, DocumentsPage, GetDocumentInput, ListDocumentsInput, SearchDocumentsInput


class Connection:
    """Named Lucid operations shared by Steps. A scripted connection can bind just the queries it uses."""

    __slots__ = ("reference", "_list", "_get", "_search", "_client")

    def __init__(
        self,
        reference: ConnectionRef,
        list_documents: Query[ListDocumentsInput, DocumentsPage],
        client: Client | _ProjectBinding | None = None,
        *,
        get_document: Query[GetDocumentInput, DocumentDetails] | None = None,
        search_documents: Query[SearchDocumentsInput, DocumentsPage] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != "lucid" or list_documents is None:
            raise ValueError("Lucid connection provider and listDocuments are required")
        for operation, definition in (
            (list_documents, LIST_DOCUMENTS_DEFINITION),
            (get_document, GET_DOCUMENT_DEFINITION),
            (search_documents, SEARCH_DOCUMENTS_DEFINITION),
        ):
            if operation is not None and operation.definition().operation != definition.operation:
                raise ValueError("Lucid connection operation identity differs")
        self.reference = reference
        self._client = client
        self._list = list_documents
        self._get = get_document
        self._search = search_documents

    def list_documents(self) -> Query[ListDocumentsInput, DocumentsPage]:
        """Return the bound document listing."""
        return self._list

    def get_document(self) -> Query[GetDocumentInput, DocumentDetails]:
        """Return the document lookup or raise if it was omitted from a scripted connection."""
        if self._get is None:
            raise ValueError("getDocument is not bound to this Lucid connection")
        return self._get

    def search_documents(self) -> Query[SearchDocumentsInput, DocumentsPage]:
        """Return the keyword search or raise if it was omitted from a scripted connection."""
        if self._search is None:
            raise ValueError("searchDocuments is not bound to this Lucid connection")
        return self._search

    async def aclose(self) -> None:
        """Close the provider client associated with this binding."""
        if self._client is not None:
            await self._client.aclose()

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Lucid connections cannot be serialized")

    def __repr__(self) -> str:
        return "lucid.Connection([REDACTED])"


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all document queries to a provider client and reference."""
    if client is None:
        raise ValueError("Lucid client is required")
    return Connection(
        reference,
        client.list_documents(),
        client,
        get_document=client.get_document(),
        search_documents=client.search_documents(),
    )


def new_connection_with_operations(
    list_documents: Query[ListDocumentsInput, DocumentsPage],
    reference: ConnectionRef,
    *,
    get_document: Query[GetDocumentInput, DocumentDetails] | None = None,
    search_documents: Query[SearchDocumentsInput, DocumentsPage] | None = None,
) -> Connection:
    """Bind scripted document queries. Existing two-argument listing calls remain supported."""
    return Connection(reference, list_documents, get_document=get_document, search_documents=search_documents)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load the configured connection and resolve its credentials per provider call."""
    binding = _load_project_connection(project, connection_name, http_client)
    return Connection(
        binding.reference,
        binding.list_documents(),
        binding,
        get_document=binding.get_document(),
        search_documents=binding.search_documents(),
    )
