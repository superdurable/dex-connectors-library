# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import ClearNamespaceInput as ClearNamespaceInput
from ._generated.models import DeleteVectorsInput as DeleteVectorsInput
from ._generated.models import DescribeIndexStatsInput as DescribeIndexStatsInput
from ._generated.models import FetchedVector as FetchedVector
from ._generated.models import FetchedVectors as FetchedVectors
from ._generated.models import FetchVectorsInput as FetchVectorsInput
from ._generated.models import IndexStats as IndexStats
from ._generated.models import ListVectorIDsInput as ListVectorIDsInput
from ._generated.models import QueryVectorsInput as QueryVectorsInput
from ._generated.models import (
    QueryVectorsOutput as QueryVectorsOutput,
)
from ._generated.models import UpdateVectorInput as UpdateVectorInput
from ._generated.models import UpsertVectorsInput as UpsertVectorsInput
from ._generated.models import (
    UpsertVectorsOutput as UpsertVectorsOutput,
)
from ._generated.models import Vector as Vector
from ._generated.models import VectorAction as VectorAction
from ._generated.models import VectorIDPage as VectorIDPage

Vector.__doc__ = "One dense vector replaced by its stable ID, with optional string metadata."
UpsertVectorsInput.__doc__ = (
    "Namespace (blank uses Pinecone's default) and 1 through 1000 vectors with unique stable IDs."
)
QueryVectorsInput.__doc__ = (
    "Namespace, dense query vector, result limit from 1 through 10000, and whether to include metadata."
)

UpsertVectorsOutput.__doc__ = "The number of vectors Pinecone accepted."
QueryVectorsOutput.__doc__ = "Pinecone's query JSON with matches and namespace, kept untouched."
