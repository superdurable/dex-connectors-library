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
from ..models import CreateIssueCommentInput, CreateIssueInput, CreateReleaseInput, DeleteIssueOutput, DeleteReleaseOutput, EditIssueInput, GetIssueInput, GetProjectInput, GetReleaseInput, Issue, IssueComment, IssuesPage, ListIssuesInput, ListReleasesInput, ListRepositoryTreeInput, ListUserProjectsInput, Project, Release, ReleasesPage, RepositoryTreePage, UpdateIssueLabelsInput, UpdateReleaseInput, UserProjectsPage

StepInput = TypeVar("StepInput")

def new_create_issue_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateIssueInput],
    created: dex.StepTarget[MutationResult[Issue]],
    provider_rejected: dex.StepTarget[MutationResult[Issue]] | None = None,
    defect: dex.StepTarget[MutationResult[Issue]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Issue]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Issue]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateIssueInput, Issue]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_issue"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_issue_step, '__module__', 'dex_connectors.gitlab.steps')

def new_create_issue_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateIssueCommentInput],
    created: dex.StepTarget[MutationResult[IssueComment]],
    provider_rejected: dex.StepTarget[MutationResult[IssueComment]] | None = None,
    defect: dex.StepTarget[MutationResult[IssueComment]] | None = None,
    uncertain: dex.StepTarget[MutationResult[IssueComment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IssueComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateIssueCommentInput, IssueComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_issue_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_issue_comment_step, '__module__', 'dex_connectors.gitlab.steps')

def new_get_issue_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetIssueInput],
    found: dex.StepTarget[QueryResult[Issue]],
    not_found: dex.StepTarget[QueryResult[Issue]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Issue]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Issue]] | None = None,
    defect: dex.StepTarget[QueryResult[Issue]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Issue]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetIssueInput, Issue]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_issue"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_issue_step, '__module__', 'dex_connectors.gitlab.steps')

def new_edit_issue_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], EditIssueInput],
    updated: dex.StepTarget[MutationResult[Issue]],
    not_found: dex.StepTarget[MutationResult[Issue]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Issue]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Issue]] | None = None,
    defect: dex.StepTarget[MutationResult[Issue]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Issue]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, EditIssueInput, Issue]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "edit_issue"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_edit_issue_step, '__module__', 'dex_connectors.gitlab.steps')

def new_lock_issue_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetIssueInput],
    locked: dex.StepTarget[MutationResult[Issue]],
    not_found: dex.StepTarget[MutationResult[Issue]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Issue]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Issue]] | None = None,
    defect: dex.StepTarget[MutationResult[Issue]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Issue]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetIssueInput, Issue]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "locked": locked,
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
            operation=_bound_operation(connection, "lock_issue"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_lock_issue_step, '__module__', 'dex_connectors.gitlab.steps')

def new_delete_issue_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetIssueInput],
    deleted: dex.StepTarget[MutationResult[DeleteIssueOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteIssueOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteIssueOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteIssueOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteIssueOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetIssueInput, DeleteIssueOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_issue"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_issue_step, '__module__', 'dex_connectors.gitlab.steps')

def new_get_project_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetProjectInput],
    found: dex.StepTarget[QueryResult[Project]],
    not_found: dex.StepTarget[QueryResult[Project]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Project]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Project]] | None = None,
    defect: dex.StepTarget[QueryResult[Project]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Project]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetProjectInput, Project]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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

setattr(new_get_project_step, '__module__', 'dex_connectors.gitlab.steps')

def new_list_issues_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListIssuesInput],
    listed: dex.StepTarget[QueryResult[IssuesPage]],
    not_found: dex.StepTarget[QueryResult[IssuesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[IssuesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[IssuesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[IssuesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[IssuesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListIssuesInput, IssuesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_issues"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_issues_step, '__module__', 'dex_connectors.gitlab.steps')

def new_update_issue_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateIssueLabelsInput],
    updated: dex.StepTarget[MutationResult[Issue]],
    not_found: dex.StepTarget[MutationResult[Issue]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Issue]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Issue]] | None = None,
    defect: dex.StepTarget[MutationResult[Issue]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Issue]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateIssueLabelsInput, Issue]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_issue_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_issue_labels_step, '__module__', 'dex_connectors.gitlab.steps')

def new_create_release_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateReleaseInput],
    created: dex.StepTarget[MutationResult[Release]],
    provider_rejected: dex.StepTarget[MutationResult[Release]] | None = None,
    defect: dex.StepTarget[MutationResult[Release]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Release]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Release]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateReleaseInput, Release]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_release"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_release_step, '__module__', 'dex_connectors.gitlab.steps')

def new_get_release_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetReleaseInput],
    found: dex.StepTarget[QueryResult[Release]],
    not_found: dex.StepTarget[QueryResult[Release]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Release]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Release]] | None = None,
    defect: dex.StepTarget[QueryResult[Release]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Release]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetReleaseInput, Release]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_release"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_release_step, '__module__', 'dex_connectors.gitlab.steps')

def new_list_releases_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListReleasesInput],
    listed: dex.StepTarget[QueryResult[ReleasesPage]],
    not_found: dex.StepTarget[QueryResult[ReleasesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ReleasesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ReleasesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ReleasesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ReleasesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListReleasesInput, ReleasesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_releases"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_releases_step, '__module__', 'dex_connectors.gitlab.steps')

def new_update_release_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateReleaseInput],
    updated: dex.StepTarget[MutationResult[Release]],
    not_found: dex.StepTarget[MutationResult[Release]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Release]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Release]] | None = None,
    defect: dex.StepTarget[MutationResult[Release]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Release]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateReleaseInput, Release]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_release"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_release_step, '__module__', 'dex_connectors.gitlab.steps')

def new_delete_release_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetReleaseInput],
    deleted: dex.StepTarget[MutationResult[DeleteReleaseOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteReleaseOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteReleaseOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeleteReleaseOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteReleaseOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteReleaseOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetReleaseInput, DeleteReleaseOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_release"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_release_step, '__module__', 'dex_connectors.gitlab.steps')

def new_list_repository_tree_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListRepositoryTreeInput],
    listed: dex.StepTarget[QueryResult[RepositoryTreePage]],
    not_found: dex.StepTarget[QueryResult[RepositoryTreePage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[RepositoryTreePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RepositoryTreePage]] | None = None,
    defect: dex.StepTarget[QueryResult[RepositoryTreePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RepositoryTreePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListRepositoryTreeInput, RepositoryTreePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_repository_tree"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_repository_tree_step, '__module__', 'dex_connectors.gitlab.steps')

def new_list_user_projects_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListUserProjectsInput],
    listed: dex.StepTarget[QueryResult[UserProjectsPage]],
    not_found: dex.StepTarget[QueryResult[UserProjectsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[UserProjectsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserProjectsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[UserProjectsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserProjectsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListUserProjectsInput, UserProjectsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("GitLab Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("GitLab Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("GitLab Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_user_projects"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_user_projects_step, '__module__', 'dex_connectors.gitlab.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
