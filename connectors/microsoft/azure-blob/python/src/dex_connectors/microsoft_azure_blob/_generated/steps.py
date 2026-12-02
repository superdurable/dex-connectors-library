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
from ..models import BlobDeleteResult, BlobDownload, BlobWriteResult, BlobsPage, ContainerDeleteResult, ContainerProperties, ContainerWriteResult, ContainersPage, CreateContainerInput, DeleteBlobInput, DeleteContainerInput, GetBlobInput, GetContainerInput, ListBlobsInput, ListContainersInput, PutBlobInput

StepInput = TypeVar("StepInput")

def new_list_containers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContainersInput],
    listed: dex.StepTarget[QueryResult[ContainersPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContainersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContainersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContainersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContainersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContainersInput, ContainersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_containers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_containers_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')

def new_get_container_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContainerInput],
    found: dex.StepTarget[QueryResult[ContainerProperties]],
    missing: dex.StepTarget[QueryResult[ContainerProperties]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContainerProperties]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContainerProperties]] | None = None,
    defect: dex.StepTarget[QueryResult[ContainerProperties]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContainerProperties]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContainerInput, ContainerProperties]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_container"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_container_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')

def new_create_container_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateContainerInput],
    created: dex.StepTarget[MutationResult[ContainerWriteResult]],
    already_exists: dex.StepTarget[MutationResult[ContainerWriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContainerWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContainerWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[ContainerWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContainerWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateContainerInput, ContainerWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if already_exists is not None:
        branches["alreadyExists"] = already_exists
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
            operation=_bound_operation(connection, "create_container"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_container_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')

def new_delete_container_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteContainerInput],
    deleted: dex.StepTarget[MutationResult[ContainerDeleteResult]],
    provider_rejected: dex.StepTarget[MutationResult[ContainerDeleteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[ContainerDeleteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContainerDeleteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteContainerInput, ContainerDeleteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_container"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_container_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')

def new_list_blobs_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBlobsInput],
    listed: dex.StepTarget[QueryResult[BlobsPage]],
    missing: dex.StepTarget[QueryResult[BlobsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BlobsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BlobsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BlobsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BlobsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBlobsInput, BlobsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "list_blobs"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_blobs_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')

def new_put_blob_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PutBlobInput],
    stored: dex.StepTarget[MutationResult[BlobWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[BlobWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[BlobWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[BlobWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BlobWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PutBlobInput, BlobWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "stored": stored,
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
            operation=_bound_operation(connection, "put_blob"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_put_blob_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')

def new_delete_blob_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteBlobInput],
    deleted: dex.StepTarget[MutationResult[BlobDeleteResult]],
    provider_rejected: dex.StepTarget[MutationResult[BlobDeleteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[BlobDeleteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BlobDeleteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteBlobInput, BlobDeleteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_blob"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_blob_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')

def new_get_blob_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetBlobInput],
    downloaded: dex.StepTarget[QueryResult[BlobDownload]],
    missing: dex.StepTarget[QueryResult[BlobDownload]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BlobDownload]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BlobDownload]] | None = None,
    defect: dex.StepTarget[QueryResult[BlobDownload]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BlobDownload]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetBlobInput, BlobDownload]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Azure Blob Storage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Azure Blob Storage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Azure Blob Storage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "downloaded": downloaded,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_blob"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_blob_step, '__module__', 'dex_connectors.microsoft_azure_blob.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
