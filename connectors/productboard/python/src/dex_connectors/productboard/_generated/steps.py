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
from ..models import ArchiveNoteInput, ArchivedNote, CreateFeatureInput, CreateTextNoteInput, DeleteFeatureInput, DeleteNoteInput, DeletedFeature, DeletedNote, FeatureMetadata, FeaturesPage, GetFeatureInput, GetNoteInput, ListFeaturesInput, ListNotesInput, NoteMetadata, NotesPage, RenameFeatureInput, RenameNoteInput, RenamedNote

StepInput = TypeVar("StepInput")

def new_list_features_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFeaturesInput],
    listed: dex.StepTarget[QueryResult[FeaturesPage]],
    provider_rejected: dex.StepTarget[QueryResult[FeaturesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FeaturesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[FeaturesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FeaturesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFeaturesInput, FeaturesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_features"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_features_step, '__module__', 'dex_connectors.productboard.steps')

def new_get_feature_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFeatureInput],
    found: dex.StepTarget[QueryResult[FeatureMetadata]],
    not_found: dex.StepTarget[QueryResult[FeatureMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[FeatureMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FeatureMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[FeatureMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FeatureMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetFeatureInput, FeatureMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_feature"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_feature_step, '__module__', 'dex_connectors.productboard.steps')

def new_create_feature_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateFeatureInput],
    created: dex.StepTarget[MutationResult[FeatureMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[FeatureMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[FeatureMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[FeatureMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FeatureMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateFeatureInput, FeatureMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_feature"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_feature_step, '__module__', 'dex_connectors.productboard.steps')

def new_rename_feature_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RenameFeatureInput],
    renamed: dex.StepTarget[MutationResult[FeatureMetadata]],
    not_found: dex.StepTarget[MutationResult[FeatureMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[FeatureMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[FeatureMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[FeatureMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FeatureMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RenameFeatureInput, FeatureMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "renamed": renamed,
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
            operation=_bound_operation(connection, "rename_feature"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_rename_feature_step, '__module__', 'dex_connectors.productboard.steps')

def new_delete_feature_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteFeatureInput],
    deleted: dex.StepTarget[MutationResult[DeletedFeature]],
    not_found: dex.StepTarget[MutationResult[DeletedFeature]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedFeature]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedFeature]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedFeature]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteFeatureInput, DeletedFeature]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_feature"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_feature_step, '__module__', 'dex_connectors.productboard.steps')

def new_list_notes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListNotesInput],
    listed: dex.StepTarget[QueryResult[NotesPage]],
    provider_rejected: dex.StepTarget[QueryResult[NotesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[NotesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[NotesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[NotesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListNotesInput, NotesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_notes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_notes_step, '__module__', 'dex_connectors.productboard.steps')

def new_get_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetNoteInput],
    found: dex.StepTarget[QueryResult[NoteMetadata]],
    not_found: dex.StepTarget[QueryResult[NoteMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[NoteMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[NoteMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[NoteMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[NoteMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetNoteInput, NoteMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_note_step, '__module__', 'dex_connectors.productboard.steps')

def new_create_text_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTextNoteInput],
    created: dex.StepTarget[MutationResult[NoteMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[NoteMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTextNoteInput, NoteMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_text_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_text_note_step, '__module__', 'dex_connectors.productboard.steps')

def new_rename_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RenameNoteInput],
    renamed: dex.StepTarget[MutationResult[RenamedNote]],
    not_found: dex.StepTarget[MutationResult[RenamedNote]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RenamedNote]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[RenamedNote]] | None = None,
    defect: dex.StepTarget[MutationResult[RenamedNote]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RenamedNote]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RenameNoteInput, RenamedNote]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "renamed": renamed,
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
            operation=_bound_operation(connection, "rename_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_rename_note_step, '__module__', 'dex_connectors.productboard.steps')

def new_archive_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ArchiveNoteInput],
    archived: dex.StepTarget[MutationResult[ArchivedNote]],
    not_found: dex.StepTarget[MutationResult[ArchivedNote]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ArchivedNote]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ArchivedNote]] | None = None,
    defect: dex.StepTarget[MutationResult[ArchivedNote]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ArchivedNote]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ArchiveNoteInput, ArchivedNote]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "archived": archived,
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
            operation=_bound_operation(connection, "archive_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_archive_note_step, '__module__', 'dex_connectors.productboard.steps')

def new_delete_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteNoteInput],
    deleted: dex.StepTarget[MutationResult[DeletedNote]],
    not_found: dex.StepTarget[MutationResult[DeletedNote]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedNote]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedNote]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedNote]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteNoteInput, DeletedNote]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Productboard Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Productboard Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Productboard Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_note_step, '__module__', 'dex_connectors.productboard.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
