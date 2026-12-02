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
from ..models import BoxFile, BoxFolder, BoxItemPage, CopyBoxFileInput, CopyBoxFolderInput, CreateBoxFileInput, CreateBoxFolderInput, CreatedBoxFile, CreatedBoxItem, DeleteFileInput, DeleteFolderInput, DeletedBoxItem, DownloadFileInput, DownloadedFile, GetFileInput, GetFolderInput, ListFolderItemsInput, SearchFilesInput, SearchFoldersInput, ShareBoxFileInput, ShareBoxFolderInput, UpdateBoxFileInput, UpdateBoxFolderInput, UpdatedBoxItem, UploadFileInput, UploadedFile

StepInput = TypeVar("StepInput")

def new_create_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateBoxFolderInput],
    created: dex.StepTarget[MutationResult[CreatedBoxItem]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateBoxFolderInput, CreatedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_folder_step, '__module__', 'dex_connectors.box.steps')

def new_copy_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CopyBoxFileInput],
    copied: dex.StepTarget[MutationResult[CreatedBoxItem]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CopyBoxFileInput, CreatedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "copied": copied,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "copy_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_copy_file_step, '__module__', 'dex_connectors.box.steps')

def new_copy_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CopyBoxFolderInput],
    copied: dex.StepTarget[MutationResult[CreatedBoxItem]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CopyBoxFolderInput, CreatedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "copied": copied,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "copy_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_copy_folder_step, '__module__', 'dex_connectors.box.steps')

def new_update_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateBoxFileInput],
    updated: dex.StepTarget[MutationResult[UpdatedBoxItem]],
    not_found: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateBoxFileInput, UpdatedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "update_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_file_step, '__module__', 'dex_connectors.box.steps')

def new_update_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateBoxFolderInput],
    updated: dex.StepTarget[MutationResult[UpdatedBoxItem]],
    not_found: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateBoxFolderInput, UpdatedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "update_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_folder_step, '__module__', 'dex_connectors.box.steps')

def new_share_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ShareBoxFileInput],
    shared: dex.StepTarget[MutationResult[UpdatedBoxItem]],
    not_found: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ShareBoxFileInput, UpdatedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "shared": shared,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "share_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_share_file_step, '__module__', 'dex_connectors.box.steps')

def new_share_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ShareBoxFolderInput],
    shared: dex.StepTarget[MutationResult[UpdatedBoxItem]],
    not_found: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ShareBoxFolderInput, UpdatedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "shared": shared,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "share_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_share_folder_step, '__module__', 'dex_connectors.box.steps')

def new_create_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateBoxFileInput],
    created: dex.StepTarget[MutationResult[CreatedBoxFile]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedBoxFile]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedBoxFile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedBoxFile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedBoxFile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateBoxFileInput, CreatedBoxFile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_file_step, '__module__', 'dex_connectors.box.steps')

def new_download_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DownloadFileInput],
    downloaded: dex.StepTarget[QueryResult[DownloadedFile]],
    not_found: dex.StepTarget[QueryResult[DownloadedFile]] | None = None,
    too_large: dex.StepTarget[QueryResult[DownloadedFile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DownloadedFile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DownloadedFile]] | None = None,
    defect: dex.StepTarget[QueryResult[DownloadedFile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DownloadedFile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, DownloadFileInput, DownloadedFile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "downloaded": downloaded,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if too_large is not None:
        branches["tooLarge"] = too_large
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
            operation=_bound_operation(connection, "download_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_download_file_step, '__module__', 'dex_connectors.box.steps')

def new_upload_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UploadFileInput],
    uploaded: dex.StepTarget[MutationResult[UploadedFile]],
    not_found: dex.StepTarget[MutationResult[UploadedFile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UploadedFile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UploadedFile]] | None = None,
    defect: dex.StepTarget[MutationResult[UploadedFile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UploadedFile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UploadFileInput, UploadedFile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "uploaded": uploaded,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "upload_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upload_file_step, '__module__', 'dex_connectors.box.steps')

def new_get_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFileInput],
    found: dex.StepTarget[QueryResult[BoxFile]],
    not_found: dex.StepTarget[QueryResult[BoxFile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BoxFile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoxFile]] | None = None,
    defect: dex.StepTarget[QueryResult[BoxFile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoxFile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetFileInput, BoxFile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_file_step, '__module__', 'dex_connectors.box.steps')

def new_get_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFolderInput],
    found: dex.StepTarget[QueryResult[BoxFolder]],
    not_found: dex.StepTarget[QueryResult[BoxFolder]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BoxFolder]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoxFolder]] | None = None,
    defect: dex.StepTarget[QueryResult[BoxFolder]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoxFolder]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetFolderInput, BoxFolder]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_folder_step, '__module__', 'dex_connectors.box.steps')

def new_list_folder_items_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFolderItemsInput],
    listed: dex.StepTarget[QueryResult[BoxItemPage]],
    not_found: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoxItemPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFolderItemsInput, BoxItemPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_folder_items"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_folder_items_step, '__module__', 'dex_connectors.box.steps')

def new_search_files_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchFilesInput],
    found: dex.StepTarget[QueryResult[BoxItemPage]],
    provider_rejected: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoxItemPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchFilesInput, BoxItemPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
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
            operation=_bound_operation(connection, "search_files"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_files_step, '__module__', 'dex_connectors.box.steps')

def new_search_folders_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchFoldersInput],
    found: dex.StepTarget[QueryResult[BoxItemPage]],
    provider_rejected: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BoxItemPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoxItemPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchFoldersInput, BoxItemPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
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
            operation=_bound_operation(connection, "search_folders"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_folders_step, '__module__', 'dex_connectors.box.steps')

def new_delete_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteFileInput],
    deleted: dex.StepTarget[MutationResult[DeletedBoxItem]],
    not_found: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteFileInput, DeletedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "delete_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_file_step, '__module__', 'dex_connectors.box.steps')

def new_delete_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteFolderInput],
    deleted: dex.StepTarget[MutationResult[DeletedBoxItem]],
    not_found: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedBoxItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedBoxItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteFolderInput, DeletedBoxItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Box Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Box Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Box Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "delete_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_folder_step, '__module__', 'dex_connectors.box.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
