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


# IndexNameInput identifies one concrete index; wildcards and aliases are excluded.
@dataclass(frozen=True, slots=True)
class IndexNameInput:
    # Index is the exact lowercase index name.
    index: str = ''


setattr(IndexNameInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# IndexResult identifies the index created or removed.
@dataclass(frozen=True, slots=True)
class IndexResult:
    # Index is the exact index name.
    index: str = ''


setattr(IndexResult, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# IndexDetails holds one index's provider metadata.
@dataclass(frozen=True, slots=True)
class IndexDetails:
    # Index is the exact provider index name.
    index: str = ''
    # Metadata contains settings, mappings, and aliases; applications must treat it as untrusted.
    metadata: Any = None


setattr(IndexDetails, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# ListIndicesInput requests metadata for accessible non-hidden indices.
@dataclass(frozen=True, slots=True)
class ListIndicesInput:
    pass


setattr(ListIndicesInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# IndexList contains the accessible index metadata.
@dataclass(frozen=True, slots=True)
class IndexList:
    # Indices is sorted by index name.
    indices: tuple[IndexDetails, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'indices', _replace_nil_slices(self.indices, 1))


IndexList.__annotations__['indices'] = tuple[IndexDetails, ...] | None
IndexList.__dataclass_fields__['indices'].type = tuple[IndexDetails, ...] | None
setattr(IndexList, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# GetDocumentInput identifies one document to read.
@dataclass(frozen=True, slots=True)
class GetDocumentInput:
    # Index is one concrete lowercase Elasticsearch index name.
    index: str = ''
    # DocumentID is the stable provider document ID.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})


setattr(GetDocumentInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# RetrievedDocument contains the complete untrusted source of one document.
@dataclass(frozen=True, slots=True)
class RetrievedDocument:
    # Index is the provider index name.
    index: str = ''
    # ID is the provider document ID.
    id: str = ''
    # Source is the document JSON, which may contain sensitive user data.
    source: Any = None


setattr(RetrievedDocument, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# IndexDocumentInput fully replaces one document under a stable caller-selected ID.
@dataclass(frozen=True, slots=True)
class IndexDocumentInput:
    # Index is one concrete lowercase Elasticsearch index name.
    index: str = ''
    # DocumentID is the stable ID used for every retry.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})
    # Source is a complete JSON object replacing the current document.
    source: Any = None


setattr(IndexDocumentInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# IndexedDocument identifies the document stored by indexDocument.
@dataclass(frozen=True, slots=True)
class IndexedDocument:
    # Index is the index that contains the document.
    index: str = ''
    # ID is the stable document ID.
    id: str = ''


setattr(IndexedDocument, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# CreateDocumentInput supplies a complete source for a provider-generated ID.
@dataclass(frozen=True, slots=True)
class CreateDocumentInput:
    # Index is one concrete lowercase index name.
    index: str = ''
    # Source is a complete JSON object without credentials or secrets.
    source: Any = None


setattr(CreateDocumentInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# UpdateDocumentInput merges absolute field values into an existing document.
@dataclass(frozen=True, slots=True)
class UpdateDocumentInput:
    # Index is one concrete lowercase index name.
    index: str = ''
    # DocumentID is the stable ID of the document to update.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})
    # Fields is a nonempty JSON object of absolute values to merge.
    fields: Any = None


setattr(UpdateDocumentInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# DeleteDocumentInput identifies one document to remove.
@dataclass(frozen=True, slots=True)
class DeleteDocumentInput:
    # Index is one concrete lowercase Elasticsearch index name.
    index: str = ''
    # DocumentID is the stable ID to remove.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})


setattr(DeleteDocumentInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# DeletedDocument reports that the target document is absent.
@dataclass(frozen=True, slots=True)
class DeletedDocument:
    # Index is the index containing the target ID.
    index: str = ''
    # ID is the stable target document ID.
    id: str = ''
    # WasDeleted reports whether this attempt removed an existing document.
    was_deleted: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'wasDeleted'})


setattr(DeletedDocument, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# SearchDocumentsInput selects an index, Lucene query, and bounded offset page.
@dataclass(frozen=True, slots=True)
class SearchDocumentsInput:
    # Index is one concrete lowercase Elasticsearch index name.
    index: str = ''
    # Query is a Lucene query string, such as title:Meridian.
    query: str = ''
    # Size is 1 through 100; zero uses ten results.
    size: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # From is a zero-based offset; from plus size may not exceed 10000.
    from_: int = _dataclass_field(default=0, metadata={'dex_json_name': 'from', 'dex_json_omit_default': True})


setattr(SearchDocumentsInput, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# SearchHit identifies one matching document and its untrusted source JSON.
@dataclass(frozen=True, slots=True)
class SearchHit:
    # Index is the index that produced this hit.
    index: str = ''
    # ID is the provider document ID.
    id: str = ''
    # Score is Elasticsearch's relevance score, if available.
    score: float | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Source is provider-owned document JSON and may contain sensitive user data.
    source: Any = None


setattr(SearchHit, '__module__', 'dex_connectors.elastic_elasticsearch.models')


# SearchPage is one bounded search result page.
@dataclass(frozen=True, slots=True)
class SearchPage:
    # Total is the provider's matching hit count or lower bound.
    total: int = 0
    # Relation is eq for an exact count or gte for a lower bound.
    relation: str = ''
    # Hits contains this page's matching documents.
    hits: tuple[SearchHit, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'hits', _replace_nil_slices(self.hits, 1))


SearchPage.__annotations__['hits'] = tuple[SearchHit, ...] | None
SearchPage.__dataclass_fields__['hits'].type = tuple[SearchHit, ...] | None
setattr(SearchPage, '__module__', 'dex_connectors.elastic_elasticsearch.models')
