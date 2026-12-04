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
from ..models import AddTaskLabelInput, ChecklistItemSummary, ChecklistItemsPage, ChecklistSummary, CommentSummary, CommentsPage, CreateChecklistItemInput, CreateCommentInput, CreateProjectInput, CreateSectionInput, CreateTaskChecklistInput, CreateTaskInput, DeleteChecklistInput, DeleteChecklistItemInput, DeleteCommentInput, DeletedChecklist, DeletedChecklistItem, DeletedComment, GetChecklistInput, GetChecklistItemInput, GetCommentInput, GetProjectInput, GetSectionInput, GetTaskInput, ListChecklistItemsInput, ListCommentsInput, ListProjectLabelsInput, ListProjectsInput, ListSectionsInput, ListTaskChecklistsInput, ListTaskLabelsInput, ListTasksInput, ProjectLabels, ProjectSummary, ProjectsPage, RemoveTaskLabelInput, RemovedTaskLabel, SectionSummary, SectionsPage, TaskChecklistsPage, TaskLabelSummary, TaskLabels, TaskSummary, TasksPage, UpdateChecklistInput, UpdateChecklistItemInput, UpdateProjectInput, UpdateSectionInput, UpdateTaskInput

StepInput = TypeVar("StepInput")

def new_list_checklist_items_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChecklistItemsInput],
    listed: dex.StepTarget[QueryResult[ChecklistItemsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ChecklistItemsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ChecklistItemsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ChecklistItemsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ChecklistItemsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChecklistItemsInput, ChecklistItemsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_checklist_items"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_checklist_items_step, '__module__', 'dex_connectors.meistertask.steps')

def new_get_checklist_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetChecklistItemInput],
    found: dex.StepTarget[QueryResult[ChecklistItemSummary]],
    not_found: dex.StepTarget[QueryResult[ChecklistItemSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ChecklistItemSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ChecklistItemSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ChecklistItemSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ChecklistItemSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetChecklistItemInput, ChecklistItemSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_checklist_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_checklist_item_step, '__module__', 'dex_connectors.meistertask.steps')

def new_update_checklist_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateChecklistItemInput],
    updated: dex.StepTarget[MutationResult[ChecklistItemSummary]],
    not_found: dex.StepTarget[MutationResult[ChecklistItemSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ChecklistItemSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ChecklistItemSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ChecklistItemSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChecklistItemSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateChecklistItemInput, ChecklistItemSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_checklist_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_checklist_item_step, '__module__', 'dex_connectors.meistertask.steps')

def new_delete_checklist_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteChecklistItemInput],
    deleted: dex.StepTarget[MutationResult[DeletedChecklistItem]],
    not_found: dex.StepTarget[MutationResult[DeletedChecklistItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedChecklistItem]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedChecklistItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedChecklistItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteChecklistItemInput, DeletedChecklistItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_checklist_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_checklist_item_step, '__module__', 'dex_connectors.meistertask.steps')

def new_create_checklist_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateChecklistItemInput],
    created: dex.StepTarget[MutationResult[ChecklistItemSummary]],
    provider_rejected: dex.StepTarget[MutationResult[ChecklistItemSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ChecklistItemSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ChecklistItemSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChecklistItemSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateChecklistItemInput, ChecklistItemSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_checklist_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_checklist_item_step, '__module__', 'dex_connectors.meistertask.steps')

def new_list_task_checklists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTaskChecklistsInput],
    listed: dex.StepTarget[QueryResult[TaskChecklistsPage]],
    provider_rejected: dex.StepTarget[QueryResult[TaskChecklistsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TaskChecklistsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TaskChecklistsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TaskChecklistsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTaskChecklistsInput, TaskChecklistsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_task_checklists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_task_checklists_step, '__module__', 'dex_connectors.meistertask.steps')

def new_get_checklist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetChecklistInput],
    found: dex.StepTarget[QueryResult[ChecklistSummary]],
    not_found: dex.StepTarget[QueryResult[ChecklistSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ChecklistSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ChecklistSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ChecklistSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ChecklistSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetChecklistInput, ChecklistSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_checklist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_checklist_step, '__module__', 'dex_connectors.meistertask.steps')

def new_update_checklist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateChecklistInput],
    updated: dex.StepTarget[MutationResult[ChecklistSummary]],
    not_found: dex.StepTarget[MutationResult[ChecklistSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ChecklistSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ChecklistSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ChecklistSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChecklistSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateChecklistInput, ChecklistSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_checklist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_checklist_step, '__module__', 'dex_connectors.meistertask.steps')

def new_delete_checklist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteChecklistInput],
    deleted: dex.StepTarget[MutationResult[DeletedChecklist]],
    not_found: dex.StepTarget[MutationResult[DeletedChecklist]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedChecklist]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedChecklist]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedChecklist]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteChecklistInput, DeletedChecklist]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_checklist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_checklist_step, '__module__', 'dex_connectors.meistertask.steps')

def new_create_task_checklist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTaskChecklistInput],
    created: dex.StepTarget[MutationResult[ChecklistSummary]],
    provider_rejected: dex.StepTarget[MutationResult[ChecklistSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ChecklistSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ChecklistSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChecklistSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTaskChecklistInput, ChecklistSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_task_checklist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_task_checklist_step, '__module__', 'dex_connectors.meistertask.steps')

def new_list_project_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListProjectLabelsInput],
    listed: dex.StepTarget[QueryResult[ProjectLabels]],
    provider_rejected: dex.StepTarget[QueryResult[ProjectLabels]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProjectLabels]] | None = None,
    defect: dex.StepTarget[QueryResult[ProjectLabels]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProjectLabels]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListProjectLabelsInput, ProjectLabels]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_project_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_project_labels_step, '__module__', 'dex_connectors.meistertask.steps')

def new_list_task_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTaskLabelsInput],
    listed: dex.StepTarget[QueryResult[TaskLabels]],
    provider_rejected: dex.StepTarget[QueryResult[TaskLabels]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TaskLabels]] | None = None,
    defect: dex.StepTarget[QueryResult[TaskLabels]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TaskLabels]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTaskLabelsInput, TaskLabels]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_task_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_task_labels_step, '__module__', 'dex_connectors.meistertask.steps')

def new_remove_task_label_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RemoveTaskLabelInput],
    removed: dex.StepTarget[MutationResult[RemovedTaskLabel]],
    not_found: dex.StepTarget[MutationResult[RemovedTaskLabel]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RemovedTaskLabel]] | None = None,
    defect: dex.StepTarget[MutationResult[RemovedTaskLabel]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RemovedTaskLabel]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RemoveTaskLabelInput, RemovedTaskLabel]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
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
            operation=_bound_operation(connection, "remove_task_label"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_task_label_step, '__module__', 'dex_connectors.meistertask.steps')

def new_add_task_label_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AddTaskLabelInput],
    added: dex.StepTarget[MutationResult[TaskLabelSummary]],
    provider_rejected: dex.StepTarget[MutationResult[TaskLabelSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[TaskLabelSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[TaskLabelSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TaskLabelSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AddTaskLabelInput, TaskLabelSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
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
            operation=_bound_operation(connection, "add_task_label"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_add_task_label_step, '__module__', 'dex_connectors.meistertask.steps')

def new_list_comments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCommentsInput],
    listed: dex.StepTarget[QueryResult[CommentsPage]],
    provider_rejected: dex.StepTarget[QueryResult[CommentsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CommentsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CommentsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CommentsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCommentsInput, CommentsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_comments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_comments_step, '__module__', 'dex_connectors.meistertask.steps')

def new_get_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCommentInput],
    found: dex.StepTarget[QueryResult[CommentSummary]],
    not_found: dex.StepTarget[QueryResult[CommentSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CommentSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CommentSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[CommentSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CommentSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCommentInput, CommentSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_comment_step, '__module__', 'dex_connectors.meistertask.steps')

def new_delete_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteCommentInput],
    deleted: dex.StepTarget[MutationResult[DeletedComment]],
    not_found: dex.StepTarget[MutationResult[DeletedComment]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedComment]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedComment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteCommentInput, DeletedComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_comment_step, '__module__', 'dex_connectors.meistertask.steps')

def new_create_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCommentInput],
    created: dex.StepTarget[MutationResult[CommentSummary]],
    provider_rejected: dex.StepTarget[MutationResult[CommentSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CommentSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[CommentSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CommentSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCommentInput, CommentSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_comment_step, '__module__', 'dex_connectors.meistertask.steps')

def new_list_sections_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSectionsInput],
    listed: dex.StepTarget[QueryResult[SectionsPage]],
    provider_rejected: dex.StepTarget[QueryResult[SectionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SectionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SectionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SectionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSectionsInput, SectionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_sections"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sections_step, '__module__', 'dex_connectors.meistertask.steps')

def new_get_section_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSectionInput],
    found: dex.StepTarget[QueryResult[SectionSummary]],
    not_found: dex.StepTarget[QueryResult[SectionSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SectionSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SectionSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[SectionSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SectionSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSectionInput, SectionSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_section"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_section_step, '__module__', 'dex_connectors.meistertask.steps')

def new_update_section_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSectionInput],
    updated: dex.StepTarget[MutationResult[SectionSummary]],
    not_found: dex.StepTarget[MutationResult[SectionSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SectionSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SectionSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[SectionSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SectionSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSectionInput, SectionSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_section"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_section_step, '__module__', 'dex_connectors.meistertask.steps')

def new_create_section_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSectionInput],
    created: dex.StepTarget[MutationResult[SectionSummary]],
    provider_rejected: dex.StepTarget[MutationResult[SectionSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SectionSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[SectionSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SectionSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSectionInput, SectionSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_section"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_section_step, '__module__', 'dex_connectors.meistertask.steps')

def new_list_projects_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListProjectsInput],
    listed: dex.StepTarget[QueryResult[ProjectsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ProjectsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProjectsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ProjectsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProjectsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListProjectsInput, ProjectsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_projects"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_projects_step, '__module__', 'dex_connectors.meistertask.steps')

def new_get_project_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetProjectInput],
    found: dex.StepTarget[QueryResult[ProjectSummary]],
    not_found: dex.StepTarget[QueryResult[ProjectSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ProjectSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProjectSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ProjectSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProjectSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetProjectInput, ProjectSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_project"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_project_step, '__module__', 'dex_connectors.meistertask.steps')

def new_update_project_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateProjectInput],
    updated: dex.StepTarget[MutationResult[ProjectSummary]],
    not_found: dex.StepTarget[MutationResult[ProjectSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ProjectSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ProjectSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ProjectSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProjectSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateProjectInput, ProjectSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_project"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_project_step, '__module__', 'dex_connectors.meistertask.steps')

def new_create_project_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateProjectInput],
    created: dex.StepTarget[MutationResult[ProjectSummary]],
    provider_rejected: dex.StepTarget[MutationResult[ProjectSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ProjectSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ProjectSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProjectSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateProjectInput, ProjectSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_project"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_project_step, '__module__', 'dex_connectors.meistertask.steps')

def new_list_tasks_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTasksInput],
    listed: dex.StepTarget[QueryResult[TasksPage]],
    provider_rejected: dex.StepTarget[QueryResult[TasksPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TasksPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TasksPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TasksPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTasksInput, TasksPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_tasks"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_tasks_step, '__module__', 'dex_connectors.meistertask.steps')

def new_get_task_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTaskInput],
    found: dex.StepTarget[QueryResult[TaskSummary]],
    not_found: dex.StepTarget[QueryResult[TaskSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TaskSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TaskSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[TaskSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TaskSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTaskInput, TaskSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_task"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_task_step, '__module__', 'dex_connectors.meistertask.steps')

def new_update_task_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTaskInput],
    updated: dex.StepTarget[MutationResult[TaskSummary]],
    not_found: dex.StepTarget[MutationResult[TaskSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TaskSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TaskSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[TaskSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TaskSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTaskInput, TaskSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_task"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_task_step, '__module__', 'dex_connectors.meistertask.steps')

def new_create_task_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTaskInput],
    created: dex.StepTarget[MutationResult[TaskSummary]],
    provider_rejected: dex.StepTarget[MutationResult[TaskSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[TaskSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[TaskSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TaskSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTaskInput, TaskSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MeisterTask Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MeisterTask Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MeisterTask Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_task"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_task_step, '__module__', 'dex_connectors.meistertask.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
