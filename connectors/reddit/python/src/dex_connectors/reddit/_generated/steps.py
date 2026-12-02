# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import CommentPage, GetPostInput, GetSubredditInput, GetSubredditRulesInput, GetUserInput, ListPostCommentsInput, ListSubredditPostsInput, ListSubredditsInput, Post, PostPage, SearchPostsInput, SearchSubredditsInput, Subreddit, SubredditPage, SubredditRules, UserProfile

StepInput = TypeVar("StepInput")

def new_get_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserInput],
    found: dex.StepTarget[QueryResult[UserProfile]],
    not_found: dex.StepTarget[QueryResult[UserProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[UserProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[UserProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserInput, UserProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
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

setattr(new_get_user_step, '__module__', 'dex_connectors.reddit.steps')

def new_get_subreddit_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubredditInput],
    found: dex.StepTarget[QueryResult[Subreddit]],
    unavailable: dex.StepTarget[QueryResult[Subreddit]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Subreddit]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Subreddit]] | None = None,
    defect: dex.StepTarget[QueryResult[Subreddit]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Subreddit]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSubredditInput, Subreddit]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if unavailable is not None:
        branches["unavailable"] = unavailable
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
            operation=_bound_operation(connection, "get_subreddit"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_subreddit_step, '__module__', 'dex_connectors.reddit.steps')

def new_get_subreddit_rules_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubredditRulesInput],
    found: dex.StepTarget[QueryResult[SubredditRules]],
    unavailable: dex.StepTarget[QueryResult[SubredditRules]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubredditRules]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubredditRules]] | None = None,
    defect: dex.StepTarget[QueryResult[SubredditRules]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubredditRules]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSubredditRulesInput, SubredditRules]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if unavailable is not None:
        branches["unavailable"] = unavailable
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
            operation=_bound_operation(connection, "get_subreddit_rules"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_subreddit_rules_step, '__module__', 'dex_connectors.reddit.steps')

def new_search_subreddits_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchSubredditsInput],
    searched: dex.StepTarget[QueryResult[SubredditPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubredditPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubredditPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubredditPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubredditPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchSubredditsInput, SubredditPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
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
            operation=_bound_operation(connection, "search_subreddits"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_subreddits_step, '__module__', 'dex_connectors.reddit.steps')

def new_list_subreddits_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubredditsInput],
    listed: dex.StepTarget[QueryResult[SubredditPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubredditPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubredditPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubredditPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubredditPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubredditsInput, SubredditPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_subreddits"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subreddits_step, '__module__', 'dex_connectors.reddit.steps')

def new_list_post_comments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPostCommentsInput],
    listed: dex.StepTarget[QueryResult[CommentPage]],
    post_unavailable: dex.StepTarget[QueryResult[CommentPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CommentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CommentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CommentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CommentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPostCommentsInput, CommentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if post_unavailable is not None:
        branches["postUnavailable"] = post_unavailable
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
            operation=_bound_operation(connection, "list_post_comments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_post_comments_step, '__module__', 'dex_connectors.reddit.steps')

def new_get_post_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPostInput],
    found: dex.StepTarget[QueryResult[Post]],
    missing: dex.StepTarget[QueryResult[Post]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Post]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Post]] | None = None,
    defect: dex.StepTarget[QueryResult[Post]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Post]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPostInput, Post]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_post"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_post_step, '__module__', 'dex_connectors.reddit.steps')

def new_list_subreddit_posts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubredditPostsInput],
    listed: dex.StepTarget[QueryResult[PostPage]],
    subreddit_unavailable: dex.StepTarget[QueryResult[PostPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PostPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PostPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PostPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PostPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubredditPostsInput, PostPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if subreddit_unavailable is not None:
        branches["subredditUnavailable"] = subreddit_unavailable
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
            operation=_bound_operation(connection, "list_subreddit_posts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subreddit_posts_step, '__module__', 'dex_connectors.reddit.steps')

def new_search_posts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchPostsInput],
    searched: dex.StepTarget[QueryResult[PostPage]],
    subreddit_unavailable: dex.StepTarget[QueryResult[PostPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PostPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PostPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PostPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PostPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchPostsInput, PostPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Reddit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Reddit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Reddit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
    }
    if subreddit_unavailable is not None:
        branches["subredditUnavailable"] = subreddit_unavailable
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
            operation=_bound_operation(connection, "search_posts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_posts_step, '__module__', 'dex_connectors.reddit.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
