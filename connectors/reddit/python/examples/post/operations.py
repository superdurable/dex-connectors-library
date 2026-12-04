# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Reddit public read Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.reddit import (
    CommentPage,
    Connection,
    GetSubredditInput,
    GetSubredditRulesInput,
    GetUserInput,
    ListPostCommentsInput,
    ListSubredditPostsInput,
    ListSubredditsInput,
    PostPage,
    SearchPostsInput,
    SearchSubredditsInput,
    Subreddit,
    SubredditPage,
    SubredditRules,
    UserProfile,
    new_get_subreddit_rules_step,
    new_get_subreddit_step,
    new_get_user_step,
    new_list_post_comments_step,
    new_list_subreddit_posts_step,
    new_list_subreddits_step,
    new_search_posts_step,
    new_search_subreddits_step,
)

CONNECTION_NAME = "reddit"


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the found result."
class _GetUserCompleted(dex.Step[QueryResult[UserProfile]]):
    def get_step_type(self) -> str:
        return "RedditGetUserCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UserProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserFlow(dex.Flow[GetUserInput]):
    """Read one public Reddit profile."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserCompleted()
        self._operation = new_get_user_step(
            step_type="RedditGetUser",
            step_input_type=GetUserInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Read one public Reddit profile.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditGetUserPython"

    def get_steps(self) -> dex.StepList[GetUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the found result."
class _GetSubredditCompleted(dex.Step[QueryResult[Subreddit]]):
    def get_step_type(self) -> str:
        return "RedditGetSubredditCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Subreddit]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubredditFlow(dex.Flow[GetSubredditInput]):
    """Read the public details of a subreddit."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubredditCompleted()
        self._operation = new_get_subreddit_step(
            step_type="RedditGetSubreddit",
            step_input_type=GetSubredditInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Read the public details of a subreddit.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditGetSubredditPython"

    def get_steps(self) -> dex.StepList[GetSubredditInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the found result."
class _GetSubredditRulesCompleted(dex.Step[QueryResult[SubredditRules]]):
    def get_step_type(self) -> str:
        return "RedditGetSubredditRulesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubredditRules]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubredditRulesFlow(dex.Flow[GetSubredditRulesInput]):
    """Read the public rules of a subreddit."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubredditRulesCompleted()
        self._operation = new_get_subreddit_rules_step(
            step_type="RedditGetSubredditRules",
            step_input_type=GetSubredditRulesInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Read the public rules of a subreddit.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditGetSubredditRulesPython"

    def get_steps(self) -> dex.StepList[GetSubredditRulesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the searched result."
class _SearchSubredditsCompleted(dex.Step[QueryResult[SubredditPage]]):
    def get_step_type(self) -> str:
        return "RedditSearchSubredditsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubredditPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchSubredditsFlow(dex.Flow[SearchSubredditsInput]):
    """Search for public subreddits."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchSubredditsCompleted()
        self._operation = new_search_subreddits_step(
            step_type="RedditSearchSubreddits",
            step_input_type=SearchSubredditsInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Search for public subreddits.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditSearchSubredditsPython"

    def get_steps(self) -> dex.StepList[SearchSubredditsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the listed result."
class _ListSubredditsCompleted(dex.Step[QueryResult[SubredditPage]]):
    def get_step_type(self) -> str:
        return "RedditListSubredditsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubredditPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubredditsFlow(dex.Flow[ListSubredditsInput]):
    """Read one page from a subreddit directory."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubredditsCompleted()
        self._operation = new_list_subreddits_step(
            step_type="RedditListSubreddits",
            step_input_type=ListSubredditsInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Read one page from a subreddit directory.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditListSubredditsPython"

    def get_steps(self) -> dex.StepList[ListSubredditsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the listed result."
class _ListPostCommentsCompleted(dex.Step[QueryResult[CommentPage]]):
    def get_step_type(self) -> str:
        return "RedditListPostCommentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CommentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPostCommentsFlow(dex.Flow[ListPostCommentsInput]):
    """Read the top-level comments on one post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPostCommentsCompleted()
        self._operation = new_list_post_comments_step(
            step_type="RedditListPostComments",
            step_input_type=ListPostCommentsInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Read the top-level comments on one post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditListPostCommentsPython"

    def get_steps(self) -> dex.StepList[ListPostCommentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the listed result."
class _ListSubredditPostsCompleted(dex.Step[QueryResult[PostPage]]):
    def get_step_type(self) -> str:
        return "RedditListSubredditPostsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PostPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubredditPostsFlow(dex.Flow[ListSubredditPostsInput]):
    """Read a sorted page of subreddit posts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubredditPostsCompleted()
        self._operation = new_list_subreddit_posts_step(
            step_type="RedditListSubredditPosts",
            step_input_type=ListSubredditPostsInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Read a sorted page of subreddit posts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditListSubredditPostsPython"

    def get_steps(self) -> dex.StepList[ListSubredditPostsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:reddit group-label:"Reddit"
# dex:explanation text:"Return the searched result."
class _SearchPostsCompleted(dex.Step[QueryResult[PostPage]]):
    def get_step_type(self) -> str:
        return "RedditSearchPostsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PostPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchPostsFlow(dex.Flow[SearchPostsInput]):
    """Read a page of matching Reddit posts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchPostsCompleted()
        self._operation = new_search_posts_step(
            step_type="RedditSearchPosts",
            step_input_type=SearchPostsInput,
            annotations={
                "groupId": "reddit",
                "groupLabel": "Reddit",
                "explanation": "Read a page of matching Reddit posts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedditSearchPostsPython"

    def get_steps(self) -> dex.StepList[SearchPostsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
