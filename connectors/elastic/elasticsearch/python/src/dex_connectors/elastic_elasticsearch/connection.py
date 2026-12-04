# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Named Elasticsearch connection and credential binding."""

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import new_project_connection as _project_connection
from .client import Client
from .models import (
    CreateDocumentInput,
    DeletedDocument,
    DeleteDocumentInput,
    GetDocumentInput,
    IndexDetails,
    IndexDocumentInput,
    IndexedDocument,
    IndexList,
    IndexNameInput,
    IndexResult,
    ListIndicesInput,
    RetrievedDocument,
    SearchDocumentsInput,
    SearchPage,
    UpdateDocumentInput,
)


class Connection(_GeneratedConnection):
    """Bind the original document operations and any additional operations used by this Flow."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        index_document: Mutation[IndexDocumentInput, IndexedDocument],
        delete_document: Mutation[DeleteDocumentInput, DeletedDocument],
        search_documents: Query[SearchDocumentsInput, SearchPage],
        client: Client | None = None,
        *,
        create_index: Mutation[IndexNameInput, IndexResult] | None = None,
        delete_index: Mutation[IndexNameInput, IndexResult] | None = None,
        get_index: Query[IndexNameInput, IndexDetails] | None = None,
        list_indices: Query[ListIndicesInput, IndexList] | None = None,
        get_document: Query[GetDocumentInput, RetrievedDocument] | None = None,
        create_document: Mutation[CreateDocumentInput, IndexedDocument] | None = None,
        update_document: Mutation[UpdateDocumentInput, IndexedDocument] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != definitions.CONNECTOR_ID:
            raise ValueError("Elasticsearch connection provider differs")
        self.reference = reference
        self._client = client
        if index_document is None:
            raise ValueError("Elasticsearch index_document operation is required")
        if index_document.definition().operation != definitions.INDEX_DOCUMENT_DEFINITION.operation:
            raise ValueError("Elasticsearch index_document operation identity differs")
        self._index_document = index_document
        if delete_document is None:
            raise ValueError("Elasticsearch delete_document operation is required")
        if delete_document.definition().operation != definitions.DELETE_DOCUMENT_DEFINITION.operation:
            raise ValueError("Elasticsearch delete_document operation identity differs")
        self._delete_document = delete_document
        if search_documents is None:
            raise ValueError("Elasticsearch search_documents operation is required")
        if search_documents.definition().operation != definitions.SEARCH_DOCUMENTS_DEFINITION.operation:
            raise ValueError("Elasticsearch search_documents operation identity differs")
        self._search_documents = search_documents
        if (
            create_index is not None
            and create_index.definition().operation != definitions.CREATE_INDEX_DEFINITION.operation
        ):
            raise ValueError("Elasticsearch create_index operation identity differs")
        if create_index is not None:
            self._create_index = create_index
        if (
            delete_index is not None
            and delete_index.definition().operation != definitions.DELETE_INDEX_DEFINITION.operation
        ):
            raise ValueError("Elasticsearch delete_index operation identity differs")
        if delete_index is not None:
            self._delete_index = delete_index
        if (
            get_index is not None
            and get_index.definition().operation != definitions.GET_INDEX_DEFINITION.operation
        ):
            raise ValueError("Elasticsearch get_index operation identity differs")
        if get_index is not None:
            self._get_index = get_index
        if (
            list_indices is not None
            and list_indices.definition().operation != definitions.LIST_INDICES_DEFINITION.operation
        ):
            raise ValueError("Elasticsearch list_indices operation identity differs")
        if list_indices is not None:
            self._list_indices = list_indices
        if (
            get_document is not None
            and get_document.definition().operation != definitions.GET_DOCUMENT_DEFINITION.operation
        ):
            raise ValueError("Elasticsearch get_document operation identity differs")
        if get_document is not None:
            self._get_document = get_document
        if (
            create_document is not None
            and create_document.definition().operation != definitions.CREATE_DOCUMENT_DEFINITION.operation
        ):
            raise ValueError("Elasticsearch create_document operation identity differs")
        if create_document is not None:
            self._create_document = create_document
        if (
            update_document is not None
            and update_document.definition().operation != definitions.UPDATE_DOCUMENT_DEFINITION.operation
        ):
            raise ValueError("Elasticsearch update_document operation identity differs")
        if update_document is not None:
            self._update_document = update_document

    def create_index(self) -> Mutation[IndexNameInput, IndexResult]:
        """Return the bound createIndex operation. An omitted custom binding raises ValueError."""
        if not hasattr(self, "_create_index"):
            raise ValueError("bind create_index before registering this Step")
        return self._create_index

    def delete_index(self) -> Mutation[IndexNameInput, IndexResult]:
        """Return the bound deleteIndex operation. An omitted custom binding raises ValueError."""
        if not hasattr(self, "_delete_index"):
            raise ValueError("bind delete_index before registering this Step")
        return self._delete_index

    def get_index(self) -> Query[IndexNameInput, IndexDetails]:
        """Return the bound getIndex operation. An omitted custom binding raises ValueError."""
        if not hasattr(self, "_get_index"):
            raise ValueError("bind get_index before registering this Step")
        return self._get_index

    def list_indices(self) -> Query[ListIndicesInput, IndexList]:
        """Return the bound listIndices operation. An omitted custom binding raises ValueError."""
        if not hasattr(self, "_list_indices"):
            raise ValueError("bind list_indices before registering this Step")
        return self._list_indices

    def get_document(self) -> Query[GetDocumentInput, RetrievedDocument]:
        """Return the bound getDocument operation. An omitted custom binding raises ValueError."""
        if not hasattr(self, "_get_document"):
            raise ValueError("bind get_document before registering this Step")
        return self._get_document

    def create_document(self) -> Mutation[CreateDocumentInput, IndexedDocument]:
        """Return the bound createDocument operation. An omitted custom binding raises ValueError."""
        if not hasattr(self, "_create_document"):
            raise ValueError("bind create_document before registering this Step")
        return self._create_document

    def update_document(self) -> Mutation[UpdateDocumentInput, IndexedDocument]:
        """Return the bound updateDocument operation. An omitted custom binding raises ValueError."""
        if not hasattr(self, "_update_document"):
            raise ValueError("bind update_document before registering this Step")
        return self._update_document


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind every operation to the named connection."""
    if client is None:
        raise ValueError("Elasticsearch client is required")
    return Connection(
        reference,
        client.index_document(),
        client.delete_document(),
        client.search_documents(),
        client,
        create_index=client.create_index(),
        delete_index=client.delete_index(),
        get_index=client.get_index(),
        list_indices=client.list_indices(),
        get_document=client.get_document(),
        create_document=client.create_document(),
        update_document=client.update_document(),
    )


def new_connection_with_operations(
    index_document: Mutation[IndexDocumentInput, IndexedDocument],
    delete_document: Mutation[DeleteDocumentInput, DeletedDocument],
    search_documents: Query[SearchDocumentsInput, SearchPage],
    reference: ConnectionRef,
    *,
    create_index: Mutation[IndexNameInput, IndexResult] | None = None,
    delete_index: Mutation[IndexNameInput, IndexResult] | None = None,
    get_index: Query[IndexNameInput, IndexDetails] | None = None,
    list_indices: Query[ListIndicesInput, IndexList] | None = None,
    get_document: Query[GetDocumentInput, RetrievedDocument] | None = None,
    create_document: Mutation[CreateDocumentInput, IndexedDocument] | None = None,
    update_document: Mutation[UpdateDocumentInput, IndexedDocument] | None = None,
) -> Connection:
    """Bind injected operations. The three original positional arguments keep their order."""
    return Connection(
        reference,
        index_document,
        delete_document,
        search_documents,
        create_index=create_index,
        delete_index=delete_index,
        get_index=get_index,
        list_indices=list_indices,
        get_document=get_document,
        create_document=create_document,
        update_document=update_document,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load the named project settings and resolve credentials on each provider attempt."""
    bound = _project_connection(project, connection_name, http_client)
    if bound._client is None:
        raise ValueError("Elasticsearch project connection requires a client")
    return new_connection(bound._client, bound.reference)
