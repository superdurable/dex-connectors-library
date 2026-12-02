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
from ..models import ClearNamespaceInput, DeleteVectorsInput, DescribeIndexStatsInput, FetchVectorsInput, FetchedVectors, IndexStats, ListVectorIDsInput, QueryVectorsInput, QueryVectorsOutput, UpdateVectorInput, UpsertVectorsInput, UpsertVectorsOutput, VectorAction, VectorIDPage

StepInput = TypeVar("StepInput")

def new_upsert_vectors_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertVectorsInput],
    upserted: dex.StepTarget[MutationResult[UpsertVectorsOutput]],
    provider_rejected: dex.StepTarget[MutationResult[UpsertVectorsOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpsertVectorsOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[UpsertVectorsOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpsertVectorsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, UpsertVectorsInput, UpsertVectorsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "upserted": upserted,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "upsert_vectors"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_vectors_step, '__module__', 'dex_connectors.pinecone.steps')

def new_query_vectors_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], QueryVectorsInput],
    queried: dex.StepTarget[QueryResult[QueryVectorsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[QueryVectorsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QueryVectorsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[QueryVectorsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QueryVectorsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, QueryVectorsInput, QueryVectorsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "queried": queried,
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
            operation=_bound_operation(connection, "query_vectors"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_query_vectors_step, '__module__', 'dex_connectors.pinecone.steps')

def new_fetch_vectors_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], FetchVectorsInput],
    fetched: dex.StepTarget[QueryResult[FetchedVectors]],
    provider_rejected: dex.StepTarget[QueryResult[FetchedVectors]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FetchedVectors]] | None = None,
    defect: dex.StepTarget[QueryResult[FetchedVectors]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FetchedVectors]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, FetchVectorsInput, FetchedVectors]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "fetched": fetched,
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
            operation=_bound_operation(connection, "fetch_vectors"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_fetch_vectors_step, '__module__', 'dex_connectors.pinecone.steps')

def new_list_vector_ids_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListVectorIDsInput],
    listed: dex.StepTarget[QueryResult[VectorIDPage]],
    provider_rejected: dex.StepTarget[QueryResult[VectorIDPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[VectorIDPage]] | None = None,
    defect: dex.StepTarget[QueryResult[VectorIDPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[VectorIDPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListVectorIDsInput, VectorIDPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_vector_ids"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_vector_ids_step, '__module__', 'dex_connectors.pinecone.steps')

def new_describe_index_stats_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DescribeIndexStatsInput],
    described: dex.StepTarget[QueryResult[IndexStats]],
    provider_rejected: dex.StepTarget[QueryResult[IndexStats]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[IndexStats]] | None = None,
    defect: dex.StepTarget[QueryResult[IndexStats]] | None = None,
    result_attribute: dex.Attribute[QueryResult[IndexStats]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, DescribeIndexStatsInput, IndexStats]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "described": described,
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
            operation=_bound_operation(connection, "describe_index_stats"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_describe_index_stats_step, '__module__', 'dex_connectors.pinecone.steps')

def new_update_vector_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateVectorInput],
    updated: dex.StepTarget[MutationResult[VectorAction]],
    provider_rejected: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    defect: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    result_attribute: dex.Attribute[MutationResult[VectorAction]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, UpdateVectorInput, VectorAction]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_vector"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_vector_step, '__module__', 'dex_connectors.pinecone.steps')

def new_delete_vectors_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteVectorsInput],
    deleted: dex.StepTarget[MutationResult[VectorAction]],
    provider_rejected: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    defect: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    result_attribute: dex.Attribute[MutationResult[VectorAction]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, DeleteVectorsInput, VectorAction]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_vectors"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_vectors_step, '__module__', 'dex_connectors.pinecone.steps')

def new_clear_namespace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ClearNamespaceInput],
    cleared: dex.StepTarget[MutationResult[VectorAction]],
    provider_rejected: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    defect: dex.StepTarget[MutationResult[VectorAction]] | None = None,
    result_attribute: dex.Attribute[MutationResult[VectorAction]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, ClearNamespaceInput, VectorAction]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinecone Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinecone Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinecone Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "cleared": cleared,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "clear_namespace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_clear_namespace_step, '__module__', 'dex_connectors.pinecone.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
