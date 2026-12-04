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
from ..models import CreateFormInput, CreateSubmissionInput, FormMetadata, FormsPage, GetFormInput, GetSubmissionInput, ListFormSubmissionsInput, ListFormsInput, SubmissionMetadata, SubmissionsPage, UpdateFormTitleInput, UpdateSubmissionInput, WriteResult

StepInput = TypeVar("StepInput")

def new_list_forms_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFormsInput],
    listed: dex.StepTarget[QueryResult[FormsPage]],
    provider_rejected: dex.StepTarget[QueryResult[FormsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FormsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[FormsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FormsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFormsInput, FormsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_forms"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_forms_step, '__module__', 'dex_connectors.jotform.steps')

def new_get_submission_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubmissionInput],
    found: dex.StepTarget[QueryResult[SubmissionMetadata]],
    not_found: dex.StepTarget[QueryResult[SubmissionMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubmissionMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubmissionMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[SubmissionMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubmissionMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSubmissionInput, SubmissionMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_submission"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_submission_step, '__module__', 'dex_connectors.jotform.steps')

def new_get_form_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFormInput],
    found: dex.StepTarget[QueryResult[FormMetadata]],
    not_found: dex.StepTarget[QueryResult[FormMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[FormMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FormMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[FormMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FormMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetFormInput, FormMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_form"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_form_step, '__module__', 'dex_connectors.jotform.steps')

def new_list_form_submissions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFormSubmissionsInput],
    listed: dex.StepTarget[QueryResult[SubmissionsPage]],
    not_found: dex.StepTarget[QueryResult[SubmissionsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubmissionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubmissionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubmissionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubmissionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFormSubmissionsInput, SubmissionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_form_submissions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_form_submissions_step, '__module__', 'dex_connectors.jotform.steps')

def new_create_form_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateFormInput],
    created: dex.StepTarget[MutationResult[WriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateFormInput, WriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_form"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_form_step, '__module__', 'dex_connectors.jotform.steps')

def new_update_form_title_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateFormTitleInput],
    updated: dex.StepTarget[MutationResult[WriteResult]],
    not_found: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateFormTitleInput, WriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_form_title"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_form_title_step, '__module__', 'dex_connectors.jotform.steps')

def new_delete_form_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFormInput],
    deleted: dex.StepTarget[MutationResult[WriteResult]],
    not_found: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetFormInput, WriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_form"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_form_step, '__module__', 'dex_connectors.jotform.steps')

def new_create_submission_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSubmissionInput],
    created: dex.StepTarget[MutationResult[WriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSubmissionInput, WriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_submission"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_submission_step, '__module__', 'dex_connectors.jotform.steps')

def new_update_submission_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSubmissionInput],
    updated: dex.StepTarget[MutationResult[WriteResult]],
    not_found: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSubmissionInput, WriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_submission"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_submission_step, '__module__', 'dex_connectors.jotform.steps')

def new_delete_submission_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubmissionInput],
    deleted: dex.StepTarget[MutationResult[WriteResult]],
    not_found: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[WriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetSubmissionInput, WriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Jotform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Jotform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Jotform Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_submission"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_submission_step, '__module__', 'dex_connectors.jotform.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
