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


# Vector is one dense Pinecone vector, replaced by ID during upsert.
@dataclass(frozen=True, slots=True)
class Vector:
    # ID is the stable vector identity.
    id: str = ''
    # Values contains the dense vector coordinates.
    values: tuple[float, ...] = ()
    # Metadata contains optional string-valued filterable attributes.
    metadata: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'values', _replace_nil_slices(self.values, 1))


Vector.__annotations__['values'] = tuple[float, ...] | None
Vector.__dataclass_fields__['values'].type = tuple[float, ...] | None
setattr(Vector, '__module__', 'dex_connectors.pinecone.models')


# UpsertVectorsInput writes one bounded vector batch.
@dataclass(frozen=True, slots=True)
class UpsertVectorsInput:
    # Namespace selects the index namespace; blank uses Pinecone's default.
    namespace: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Vectors are replaced by ID; each ID must be stable across retries.
    vectors: tuple[Vector, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'vectors', _replace_nil_slices(self.vectors, 1))


UpsertVectorsInput.__annotations__['vectors'] = tuple[Vector, ...] | None
UpsertVectorsInput.__dataclass_fields__['vectors'].type = tuple[Vector, ...] | None
setattr(UpsertVectorsInput, '__module__', 'dex_connectors.pinecone.models')


# UpsertVectorsOutput reports Pinecone's accepted vector count.
@dataclass(frozen=True, slots=True)
class UpsertVectorsOutput:
    # UpsertedCount is the number of vectors accepted.
    upserted_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'upsertedCount'})


setattr(UpsertVectorsOutput, '__module__', 'dex_connectors.pinecone.models')


# QueryVectorsInput searches by one dense vector.
@dataclass(frozen=True, slots=True)
class QueryVectorsInput:
    # Namespace selects the index namespace.
    namespace: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Vector is the dense query vector.
    vector: tuple[float, ...] = ()
    # TopK is the result limit from 1 through 10000.
    top_k: int = _dataclass_field(default=0, metadata={'dex_json_name': 'topK'})
    # IncludeMetadata requests stored metadata in matches.
    include_metadata: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'includeMetadata', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'vector', _replace_nil_slices(self.vector, 1))


QueryVectorsInput.__annotations__['vector'] = tuple[float, ...] | None
QueryVectorsInput.__dataclass_fields__['vector'].type = tuple[float, ...] | None
setattr(QueryVectorsInput, '__module__', 'dex_connectors.pinecone.models')


# QueryVectorsOutput preserves Pinecone's JSON response.
@dataclass(frozen=True, slots=True)
class QueryVectorsOutput:
    # Data contains matches and the namespace, with provider fields preserved.
    data: Any = None


setattr(QueryVectorsOutput, '__module__', 'dex_connectors.pinecone.models')


# FetchVectorsInput selects IDs from one index namespace.
@dataclass(frozen=True, slots=True)
class FetchVectorsInput:
    # Namespace selects the index namespace; blank uses Pinecone's default.
    namespace: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # IDs contains one or more vector IDs.
    ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ids', _replace_nil_slices(self.ids, 1))


FetchVectorsInput.__annotations__['ids'] = tuple[str, ...] | None
FetchVectorsInput.__dataclass_fields__['ids'].type = tuple[str, ...] | None
setattr(FetchVectorsInput, '__module__', 'dex_connectors.pinecone.models')


# FetchedVector contains an ID and dense values, excluding stored metadata.
@dataclass(frozen=True, slots=True)
class FetchedVector:
    # ID is the stable vector ID.
    id: str = ''
    # Values contains the dense coordinates.
    values: tuple[float, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'values', _replace_nil_slices(self.values, 1))


FetchedVector.__annotations__['values'] = tuple[float, ...] | None
FetchedVector.__dataclass_fields__['values'].type = tuple[float, ...] | None
setattr(FetchedVector, '__module__', 'dex_connectors.pinecone.models')


# FetchedVectors is the bounded set returned by Pinecone.
@dataclass(frozen=True, slots=True)
class FetchedVectors:
    # Namespace is the requested index namespace.
    namespace: str = ''
    # Vectors contains matching IDs, sorted by ID.
    vectors: tuple[FetchedVector, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'vectors', _replace_nil_slices(self.vectors, 1))


FetchedVectors.__annotations__['vectors'] = tuple[FetchedVector, ...] | None
FetchedVectors.__dataclass_fields__['vectors'].type = tuple[FetchedVector, ...] | None
setattr(FetchedVectors, '__module__', 'dex_connectors.pinecone.models')


# ListVectorIDsInput selects a page in a serverless index namespace.
@dataclass(frozen=True, slots=True)
class ListVectorIDsInput:
    # Namespace selects the index namespace; blank uses Pinecone's default.
    namespace: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Prefix restricts IDs to this prefix; blank includes all IDs.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is a positive page size; zero uses Pinecone's default of 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PaginationToken continues a previous page; blank starts at the first page.
    pagination_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'paginationToken', 'dex_json_omit_default': True})


setattr(ListVectorIDsInput, '__module__', 'dex_connectors.pinecone.models')


# VectorIDPage is one sorted page of vector IDs.
@dataclass(frozen=True, slots=True)
class VectorIDPage:
    # IDs contains the returned vector IDs.
    ids: tuple[str, ...] = ()
    # NextToken is blank at the end of the listing.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ids', _replace_nil_slices(self.ids, 1))


VectorIDPage.__annotations__['ids'] = tuple[str, ...] | None
VectorIDPage.__dataclass_fields__['ids'].type = tuple[str, ...] | None
setattr(VectorIDPage, '__module__', 'dex_connectors.pinecone.models')


# DescribeIndexStatsInput requests statistics for the configured index.
@dataclass(frozen=True, slots=True)
class DescribeIndexStatsInput:
    pass


setattr(DescribeIndexStatsInput, '__module__', 'dex_connectors.pinecone.models')


# IndexStats summarizes index dimension and vector counts.
@dataclass(frozen=True, slots=True)
class IndexStats:
    # Dimension is the configured dense-vector dimension.
    dimension: int = 0
    # TotalVectorCount is the sum of vectors across namespaces.
    total_vector_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalVectorCount'})


setattr(IndexStats, '__module__', 'dex_connectors.pinecone.models')


# UpdateVectorInput sets dense values or selected metadata on one vector.
@dataclass(frozen=True, slots=True)
class UpdateVectorInput:
    # Namespace selects the index namespace; blank uses Pinecone's default.
    namespace: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ID is the existing vector ID.
    id: str = ''
    # Values replace the vector coordinates when nonempty.
    values: tuple[float, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # SetMetadata adds or replaces these string-valued metadata fields.
    set_metadata: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_name': 'setMetadata', 'dex_json_omit_default': True})


setattr(UpdateVectorInput, '__module__', 'dex_connectors.pinecone.models')


# VectorAction records the namespace and IDs affected by a write.
@dataclass(frozen=True, slots=True)
class VectorAction:
    # Namespace is the target index namespace.
    namespace: str = ''
    # IDs contains targeted IDs; empty for a whole-namespace clear.
    ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(VectorAction, '__module__', 'dex_connectors.pinecone.models')


# DeleteVectorsInput selects IDs to remove from one namespace.
@dataclass(frozen=True, slots=True)
class DeleteVectorsInput:
    # Namespace selects the index namespace; blank uses Pinecone's default.
    namespace: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # IDs contains one or more vector IDs.
    ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ids', _replace_nil_slices(self.ids, 1))


DeleteVectorsInput.__annotations__['ids'] = tuple[str, ...] | None
DeleteVectorsInput.__dataclass_fields__['ids'].type = tuple[str, ...] | None
setattr(DeleteVectorsInput, '__module__', 'dex_connectors.pinecone.models')


# ClearNamespaceInput names the namespace to empty.
@dataclass(frozen=True, slots=True)
class ClearNamespaceInput:
    # Namespace must be an explicit nonempty namespace.
    namespace: str = ''


setattr(ClearNamespaceInput, '__module__', 'dex_connectors.pinecone.models')
