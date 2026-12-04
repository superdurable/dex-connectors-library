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
from ..models import Branch, BranchPage, BranchRefInput, CreateBranchInput, CreatePullRequestCommentInput, CreatePullRequestInput, CreateRepositoryInput, DeleteRepositoryInput, DeletedBranch, DeletedPullRequestComment, DeletedRepository, GetPullRequestInput, GetRepositoryInput, ListBranchesInput, ListPullRequestsInput, ListRepositoriesInput, PullRequest, PullRequestActionInput, PullRequestComment, PullRequestCommentIDInput, PullRequestCommentPage, PullRequestPage, Repository, RepositoryPage, UpdatePullRequestCommentInput, UpdatePullRequestTitleInput, UpdateRepositoryInput

StepInput = TypeVar("StepInput")

def new_list_branches_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBranchesInput],
    listed: dex.StepTarget[QueryResult[BranchPage]],
    not_found: dex.StepTarget[QueryResult[BranchPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BranchPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BranchPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BranchPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BranchPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBranchesInput, BranchPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_branches"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_branches_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_get_branch_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], BranchRefInput],
    found: dex.StepTarget[QueryResult[Branch]],
    not_found: dex.StepTarget[QueryResult[Branch]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Branch]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Branch]] | None = None,
    defect: dex.StepTarget[QueryResult[Branch]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Branch]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, BranchRefInput, Branch]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_branch"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_branch_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_create_branch_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateBranchInput],
    created: dex.StepTarget[MutationResult[Branch]],
    not_found: dex.StepTarget[MutationResult[Branch]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Branch]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Branch]] | None = None,
    defect: dex.StepTarget[MutationResult[Branch]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Branch]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateBranchInput, Branch]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_branch"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_branch_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_delete_branch_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], BranchRefInput],
    deleted: dex.StepTarget[MutationResult[DeletedBranch]],
    not_found: dex.StepTarget[MutationResult[DeletedBranch]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedBranch]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedBranch]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedBranch]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, BranchRefInput, DeletedBranch]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_branch"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_branch_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_list_pull_request_comments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullRequestActionInput],
    listed: dex.StepTarget[QueryResult[PullRequestCommentPage]],
    not_found: dex.StepTarget[QueryResult[PullRequestCommentPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PullRequestCommentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PullRequestCommentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PullRequestCommentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PullRequestCommentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, PullRequestActionInput, PullRequestCommentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_pull_request_comments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_pull_request_comments_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_get_pull_request_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullRequestCommentIDInput],
    found: dex.StepTarget[QueryResult[PullRequestComment]],
    not_found: dex.StepTarget[QueryResult[PullRequestComment]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PullRequestComment]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PullRequestComment]] | None = None,
    defect: dex.StepTarget[QueryResult[PullRequestComment]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PullRequestComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, PullRequestCommentIDInput, PullRequestComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_pull_request_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_pull_request_comment_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_create_pull_request_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePullRequestCommentInput],
    created: dex.StepTarget[MutationResult[PullRequestComment]],
    provider_rejected: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    uncertain: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequestComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePullRequestCommentInput, PullRequestComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_pull_request_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_pull_request_comment_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_update_pull_request_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdatePullRequestCommentInput],
    updated: dex.StepTarget[MutationResult[PullRequestComment]],
    not_found: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequestComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdatePullRequestCommentInput, PullRequestComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_pull_request_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_pull_request_comment_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_delete_pull_request_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullRequestCommentIDInput],
    deleted: dex.StepTarget[MutationResult[DeletedPullRequestComment]],
    not_found: dex.StepTarget[MutationResult[DeletedPullRequestComment]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedPullRequestComment]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedPullRequestComment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedPullRequestComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PullRequestCommentIDInput, DeletedPullRequestComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_pull_request_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_pull_request_comment_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_resolve_pull_request_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullRequestCommentIDInput],
    resolved: dex.StepTarget[MutationResult[PullRequestComment]],
    not_found: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequestComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PullRequestCommentIDInput, PullRequestComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "resolved": resolved,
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
            operation=_bound_operation(connection, "resolve_pull_request_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_resolve_pull_request_comment_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_unresolve_pull_request_comment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullRequestCommentIDInput],
    unresolved: dex.StepTarget[MutationResult[PullRequestComment]],
    not_found: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequestComment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequestComment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PullRequestCommentIDInput, PullRequestComment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unresolved": unresolved,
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
            operation=_bound_operation(connection, "unresolve_pull_request_comment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unresolve_pull_request_comment_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_create_pull_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePullRequestInput],
    created: dex.StepTarget[MutationResult[PullRequest]],
    provider_rejected: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    uncertain: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequest]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePullRequestInput, PullRequest]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_pull_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_pull_request_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_merge_pull_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullRequestActionInput],
    merged: dex.StepTarget[MutationResult[PullRequest]],
    not_found: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequest]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PullRequestActionInput, PullRequest]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "merged": merged,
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
            operation=_bound_operation(connection, "merge_pull_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_merge_pull_request_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_decline_pull_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullRequestActionInput],
    declined: dex.StepTarget[MutationResult[PullRequest]],
    not_found: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequest]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PullRequestActionInput, PullRequest]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "declined": declined,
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
            operation=_bound_operation(connection, "decline_pull_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_decline_pull_request_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_create_repository_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateRepositoryInput],
    created: dex.StepTarget[MutationResult[Repository]],
    not_found: dex.StepTarget[MutationResult[Repository]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Repository]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Repository]] | None = None,
    defect: dex.StepTarget[MutationResult[Repository]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Repository]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateRepositoryInput, Repository]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_repository"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_repository_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_update_repository_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateRepositoryInput],
    updated: dex.StepTarget[MutationResult[Repository]],
    not_found: dex.StepTarget[MutationResult[Repository]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Repository]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Repository]] | None = None,
    defect: dex.StepTarget[MutationResult[Repository]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Repository]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateRepositoryInput, Repository]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_repository"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_repository_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_delete_repository_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteRepositoryInput],
    deleted: dex.StepTarget[MutationResult[DeletedRepository]],
    not_found: dex.StepTarget[MutationResult[DeletedRepository]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedRepository]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedRepository]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedRepository]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedRepository]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteRepositoryInput, DeletedRepository]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_repository"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_repository_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_get_repository_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetRepositoryInput],
    found: dex.StepTarget[QueryResult[Repository]],
    not_found: dex.StepTarget[QueryResult[Repository]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Repository]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Repository]] | None = None,
    defect: dex.StepTarget[QueryResult[Repository]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Repository]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetRepositoryInput, Repository]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_repository"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_repository_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_get_pull_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPullRequestInput],
    found: dex.StepTarget[QueryResult[PullRequest]],
    not_found: dex.StepTarget[QueryResult[PullRequest]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PullRequest]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PullRequest]] | None = None,
    defect: dex.StepTarget[QueryResult[PullRequest]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PullRequest]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPullRequestInput, PullRequest]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_pull_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_pull_request_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_update_pull_request_title_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdatePullRequestTitleInput],
    updated: dex.StepTarget[MutationResult[PullRequest]],
    not_found: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    defect: dex.StepTarget[MutationResult[PullRequest]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PullRequest]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdatePullRequestTitleInput, PullRequest]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_pull_request_title"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_pull_request_title_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_list_repositories_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListRepositoriesInput],
    listed: dex.StepTarget[QueryResult[RepositoryPage]],
    not_found: dex.StepTarget[QueryResult[RepositoryPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[RepositoryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RepositoryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[RepositoryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RepositoryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListRepositoriesInput, RepositoryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_repositories"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_repositories_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')

def new_list_pull_requests_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPullRequestsInput],
    listed: dex.StepTarget[QueryResult[PullRequestPage]],
    not_found: dex.StepTarget[QueryResult[PullRequestPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PullRequestPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PullRequestPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PullRequestPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PullRequestPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPullRequestsInput, PullRequestPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Bitbucket Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Bitbucket Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Bitbucket Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_pull_requests"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_pull_requests_step, '__module__', 'dex_connectors.atlassian_bitbucket.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
