# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import CreateDocumentInput, DeleteDocumentInput, DeletedDocument, GetDocumentInput, IndexDetails, IndexDocumentInput, IndexList, IndexNameInput, IndexResult, IndexedDocument, ListIndicesInput, RetrievedDocument, SearchDocumentsInput, SearchPage, UpdateDocumentInput

StepInput = TypeVar("StepInput")

def new_create_index_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], IndexNameInput],
    present: dex.StepTarget[MutationResult[IndexResult]],
    provider_rejected: dex.StepTarget[MutationResult[IndexResult]] | None = None,
    defect: dex.StepTarget[MutationResult[IndexResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IndexResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, IndexNameInput, IndexResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "present": present,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_index"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_index_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_delete_index_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], IndexNameInput],
    absent: dex.StepTarget[MutationResult[IndexResult]],
    provider_rejected: dex.StepTarget[MutationResult[IndexResult]] | None = None,
    defect: dex.StepTarget[MutationResult[IndexResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IndexResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, IndexNameInput, IndexResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "absent": absent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_index"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_index_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_get_index_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], IndexNameInput],
    found: dex.StepTarget[QueryResult[IndexDetails]],
    not_found: dex.StepTarget[QueryResult[IndexDetails]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[IndexDetails]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[IndexDetails]] | None = None,
    defect: dex.StepTarget[QueryResult[IndexDetails]] | None = None,
    result_attribute: dex.Attribute[QueryResult[IndexDetails]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, IndexNameInput, IndexDetails]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_index"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_index_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_list_indices_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListIndicesInput],
    found: dex.StepTarget[QueryResult[IndexList]],
    provider_rejected: dex.StepTarget[QueryResult[IndexList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[IndexList]] | None = None,
    defect: dex.StepTarget[QueryResult[IndexList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[IndexList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListIndicesInput, IndexList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_indices"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_indices_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_get_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDocumentInput],
    found: dex.StepTarget[QueryResult[RetrievedDocument]],
    not_found: dex.StepTarget[QueryResult[RetrievedDocument]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[RetrievedDocument]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RetrievedDocument]] | None = None,
    defect: dex.StepTarget[QueryResult[RetrievedDocument]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RetrievedDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDocumentInput, RetrievedDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_document_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_index_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], IndexDocumentInput],
    indexed: dex.StepTarget[MutationResult[IndexedDocument]],
    provider_rejected: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    defect: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IndexedDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, IndexDocumentInput, IndexedDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "indexed": indexed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "index_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_index_document_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_create_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDocumentInput],
    created: dex.StepTarget[MutationResult[IndexedDocument]],
    provider_rejected: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    uncertain: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    defect: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IndexedDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDocumentInput, IndexedDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_document_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_update_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateDocumentInput],
    updated: dex.StepTarget[MutationResult[IndexedDocument]],
    not_found: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    defect: dex.StepTarget[MutationResult[IndexedDocument]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IndexedDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateDocumentInput, IndexedDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_document_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_delete_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteDocumentInput],
    absent: dex.StepTarget[MutationResult[DeletedDocument]],
    index_not_found: dex.StepTarget[MutationResult[DeletedDocument]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedDocument]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedDocument]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteDocumentInput, DeletedDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "absent": absent,
    }
    if index_not_found is not None:
        branches["indexNotFound"] = index_not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_document_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')

def new_search_documents_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchDocumentsInput],
    found: dex.StepTarget[QueryResult[SearchPage]],
    index_not_found: dex.StepTarget[QueryResult[SearchPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SearchPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SearchPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SearchPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SearchPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchDocumentsInput, SearchPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Elasticsearch Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Elasticsearch Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Elasticsearch Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if index_not_found is not None:
        branches["indexNotFound"] = index_not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_documents"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_documents_step, '__module__', 'dex_connectors.elastic_elasticsearch.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
