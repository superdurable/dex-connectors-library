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
from ..models import CreatePageInput, CreatePostInput, CreatedPost, DeletePageInput, DeletePostInput, GetPageInput, GetPostInput, GetUserInput, ListPagesInput, ListPostsInput, ListUsersInput, Page, PagePage, Post, PostPage, UpdatePageInput, UpdatePostInput, UpdateUserInput, User, UserPage

StepInput = TypeVar("StepInput")

def new_create_post_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePostInput],
    created: dex.StepTarget[MutationResult[CreatedPost]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedPost]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePostInput, CreatedPost]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_post"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_post_step, '__module__', 'dex_connectors.wordpress.steps')

def new_get_post_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPostInput],
    found: dex.StepTarget[QueryResult[Post]],
    not_found: dex.StepTarget[QueryResult[Post]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Post]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Post]] | None = None,
    defect: dex.StepTarget[QueryResult[Post]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Post]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPostInput, Post]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_post"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_post_step, '__module__', 'dex_connectors.wordpress.steps')

def new_list_posts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPostsInput],
    listed: dex.StepTarget[QueryResult[PostPage]],
    provider_rejected: dex.StepTarget[QueryResult[PostPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PostPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PostPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PostPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPostsInput, PostPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_posts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_posts_step, '__module__', 'dex_connectors.wordpress.steps')

def new_update_post_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdatePostInput],
    updated: dex.StepTarget[MutationResult[CreatedPost]],
    not_found: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedPost]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdatePostInput, CreatedPost]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_post"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_post_step, '__module__', 'dex_connectors.wordpress.steps')

def new_delete_post_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeletePostInput],
    deleted: dex.StepTarget[MutationResult[CreatedPost]],
    not_found: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedPost]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedPost]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeletePostInput, CreatedPost]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_post"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_post_step, '__module__', 'dex_connectors.wordpress.steps')

def new_create_page_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePageInput],
    created: dex.StepTarget[MutationResult[Page]],
    not_found: dex.StepTarget[MutationResult[Page]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Page]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Page]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Page]] | None = None,
    defect: dex.StepTarget[MutationResult[Page]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Page]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePageInput, Page]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_page"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_page_step, '__module__', 'dex_connectors.wordpress.steps')

def new_get_page_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPageInput],
    found: dex.StepTarget[QueryResult[Page]],
    not_found: dex.StepTarget[QueryResult[Page]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Page]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Page]] | None = None,
    defect: dex.StepTarget[QueryResult[Page]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Page]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPageInput, Page]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_page"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_page_step, '__module__', 'dex_connectors.wordpress.steps')

def new_list_pages_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPagesInput],
    listed: dex.StepTarget[QueryResult[PagePage]],
    not_found: dex.StepTarget[QueryResult[PagePage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PagePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PagePage]] | None = None,
    defect: dex.StepTarget[QueryResult[PagePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PagePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPagesInput, PagePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_pages"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_pages_step, '__module__', 'dex_connectors.wordpress.steps')

def new_update_page_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdatePageInput],
    updated: dex.StepTarget[MutationResult[Page]],
    not_found: dex.StepTarget[MutationResult[Page]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Page]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Page]] | None = None,
    defect: dex.StepTarget[MutationResult[Page]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Page]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdatePageInput, Page]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_page"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_page_step, '__module__', 'dex_connectors.wordpress.steps')

def new_delete_page_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeletePageInput],
    deleted: dex.StepTarget[MutationResult[Page]],
    not_found: dex.StepTarget[MutationResult[Page]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Page]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Page]] | None = None,
    defect: dex.StepTarget[MutationResult[Page]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Page]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeletePageInput, Page]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_page"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_page_step, '__module__', 'dex_connectors.wordpress.steps')

def new_get_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserInput],
    found: dex.StepTarget[QueryResult[User]],
    not_found: dex.StepTarget[QueryResult[User]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[User]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[User]] | None = None,
    defect: dex.StepTarget[QueryResult[User]] | None = None,
    result_attribute: dex.Attribute[QueryResult[User]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserInput, User]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_step, '__module__', 'dex_connectors.wordpress.steps')

def new_list_users_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListUsersInput],
    listed: dex.StepTarget[QueryResult[UserPage]],
    not_found: dex.StepTarget[QueryResult[UserPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[UserPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserPage]] | None = None,
    defect: dex.StepTarget[QueryResult[UserPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListUsersInput, UserPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_users"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_users_step, '__module__', 'dex_connectors.wordpress.steps')

def new_update_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateUserInput],
    updated: dex.StepTarget[MutationResult[User]],
    not_found: dex.StepTarget[MutationResult[User]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[User]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[User]] | None = None,
    defect: dex.StepTarget[MutationResult[User]] | None = None,
    result_attribute: dex.Attribute[MutationResult[User]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateUserInput, User]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("WordPress Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("WordPress Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("WordPress Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_user_step, '__module__', 'dex_connectors.wordpress.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
