# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListDocumentsInput selects one bounded collection page in the default Firestore database.
@dataclass(frozen=True, slots=True)
class ListDocumentsInput:
    # ProjectID is the Google Cloud project ID shown in Firestore Databases.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # CollectionID is the top-level collection ID shown in Firestore Documents.
    collection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'collectionId'})
    # PageSize limits this page to 1 through 100 documents; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is returned by the previous page; blank selects the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListDocumentsInput, '__module__', 'dex_connectors.google_firestore.models')


# FirestoreDocument contains a document identity and its Firestore REST Value fields.
@dataclass(frozen=True, slots=True)
class FirestoreDocument:
    # Name is the full document resource name.
    name: str = ''
    # FieldsJSON is the document fields as canonical JSON; never persist secret fields.
    fields_json: str = _dataclass_field(default='', metadata={'dex_json_name': 'fieldsJson', 'dex_json_omit_default': True})


setattr(FirestoreDocument, '__module__', 'dex_connectors.google_firestore.models')


# DocumentDetailsPage contains one page of full document values and a next cursor.
@dataclass(frozen=True, slots=True)
class DocumentDetailsPage:
    # Documents are the returned document values.
    documents: tuple[FirestoreDocument, ...] = ()
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'documents', _replace_nil_slices(self.documents, 1))


DocumentDetailsPage.__annotations__['documents'] = tuple[FirestoreDocument, ...] | None
DocumentDetailsPage.__dataclass_fields__['documents'].type = tuple[FirestoreDocument, ...] | None
setattr(DocumentDetailsPage, '__module__', 'dex_connectors.google_firestore.models')


# GetDocumentInput selects a document in the default database.
@dataclass(frozen=True, slots=True)
class GetDocumentInput:
    # ProjectID is the project ID from Firestore Databases.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # CollectionID is the top-level collection ID.
    collection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'collectionId'})
    # DocumentID is the document ID within that collection.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})


setattr(GetDocumentInput, '__module__', 'dex_connectors.google_firestore.models')


# WriteDocumentInput supplies Firestore REST Value JSON for a chosen document ID.
@dataclass(frozen=True, slots=True)
class WriteDocumentInput:
    # ProjectID is the project ID from Firestore Databases.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # CollectionID is the top-level collection ID.
    collection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'collectionId'})
    # DocumentID is a chosen document ID within that collection.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})
    # FieldsJSON is a JSON object of field names to Firestore REST Value objects; never include secrets.
    fields_json: str = _dataclass_field(default='', metadata={'dex_json_name': 'fieldsJson'})


setattr(WriteDocumentInput, '__module__', 'dex_connectors.google_firestore.models')


# RunDocumentQueryInput supplies a Firestore structuredQuery JSON object.
@dataclass(frozen=True, slots=True)
class RunDocumentQueryInput:
    # ProjectID is the project ID from Firestore Databases.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # StructuredQueryJSON is a Firestore REST structuredQuery object with an explicit limit.
    structured_query_json: str = _dataclass_field(default='', metadata={'dex_json_name': 'structuredQueryJson'})


setattr(RunDocumentQueryInput, '__module__', 'dex_connectors.google_firestore.models')


# QueriedDocuments contains documents returned by one bounded structured query.
@dataclass(frozen=True, slots=True)
class QueriedDocuments:
    # Documents are the query matches.
    documents: tuple[FirestoreDocument, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'documents', _replace_nil_slices(self.documents, 1))


QueriedDocuments.__annotations__['documents'] = tuple[FirestoreDocument, ...] | None
QueriedDocuments.__dataclass_fields__['documents'].type = tuple[FirestoreDocument, ...] | None
setattr(QueriedDocuments, '__module__', 'dex_connectors.google_firestore.models')


# ListRootCollectionsInput selects a page of top-level collection IDs.
@dataclass(frozen=True, slots=True)
class ListRootCollectionsInput:
    # ProjectID is the project ID from Firestore Databases.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # PageSize is 1 through 100; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is the opaque cursor returned by the prior page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListRootCollectionsInput, '__module__', 'dex_connectors.google_firestore.models')


# CollectionsPage contains root collection IDs and the next cursor.
@dataclass(frozen=True, slots=True)
class CollectionsPage:
    # CollectionIDs are top-level collections in the default database.
    collection_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'collectionIds'})
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'collection_ids', _replace_nil_slices(self.collection_ids, 1))


CollectionsPage.__annotations__['collection_ids'] = tuple[str, ...] | None
CollectionsPage.__dataclass_fields__['collection_ids'].type = tuple[str, ...] | None
setattr(CollectionsPage, '__module__', 'dex_connectors.google_firestore.models')


# Document identifies a Firestore document by its full resource name.
@dataclass(frozen=True, slots=True)
class Document:
    # Name has the form projects/{project-id}/databases/(default)/documents/{collection-id}/{document-id}.
    name: str = ''


setattr(Document, '__module__', 'dex_connectors.google_firestore.models')


# DocumentsPage holds one page of document names and its next cursor.
@dataclass(frozen=True, slots=True)
class DocumentsPage:
    # Documents are visible to the authorized Google identity.
    documents: tuple[Document, ...] = ()
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'documents', _replace_nil_slices(self.documents, 1))


DocumentsPage.__annotations__['documents'] = tuple[Document, ...] | None
DocumentsPage.__dataclass_fields__['documents'].type = tuple[Document, ...] | None
setattr(DocumentsPage, '__module__', 'dex_connectors.google_firestore.models')
