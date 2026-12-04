# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "reddit"
PROVIDER = "reddit"
GET_USER_OPERATION_ID = "getUser"
GET_SUBREDDIT_OPERATION_ID = "getSubreddit"
GET_SUBREDDIT_RULES_OPERATION_ID = "getSubredditRules"
SEARCH_SUBREDDITS_OPERATION_ID = "searchSubreddits"
LIST_SUBREDDITS_OPERATION_ID = "listSubreddits"
LIST_POST_COMMENTS_OPERATION_ID = "listPostComments"
GET_POST_OPERATION_ID = "getPost"
LIST_SUBREDDIT_POSTS_OPERATION_ID = "listSubredditPosts"
SEARCH_POSTS_OPERATION_ID = "searchPosts"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MISSING = "missing"
NOT_FOUND = "notFound"
POST_UNAVAILABLE = "postUnavailable"
PROVIDER_REJECTED = "providerRejected"
SEARCHED = "searched"
SUBREDDIT_UNAVAILABLE = "subredditUnavailable"
UNAVAILABLE = "unavailable"

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Reddit returned the public user profile.", False),
        BranchDefinition(NOT_FOUND, "The user is missing or unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "Reddit rejected the profile read.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned malformed or oversized profile data.", True),
        BranchDefinition(DEFECT, "The username or OAuth connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBREDDIT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBREDDIT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Reddit returned the subreddit.", False),
        BranchDefinition(UNAVAILABLE, "The subreddit is missing, private, banned, or restricted.", True),
        BranchDefinition(PROVIDER_REJECTED, "Reddit rejected the subreddit read.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned malformed or oversized subreddit data.", True),
        BranchDefinition(DEFECT, "The subreddit name or OAuth connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBREDDIT_RULES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBREDDIT_RULES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Reddit returned the community rules; the list can be empty.", False),
        BranchDefinition(UNAVAILABLE, "The subreddit is missing, private, banned, or restricted.", True),
        BranchDefinition(PROVIDER_REJECTED, "Reddit rejected the rules read.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned malformed or oversized rules.", True),
        BranchDefinition(DEFECT, "The subreddit name or OAuth connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_SUBREDDITS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_SUBREDDITS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Reddit returned a page of subreddits; it can be empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Reddit rejected the subreddit search.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned a malformed or oversized subreddit page.", True),
        BranchDefinition(DEFECT, "The query, cursor, or OAuth connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBREDDITS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBREDDITS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Reddit returned one page of communities; it can be empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Reddit rejected the directory read.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned a malformed or oversized directory page.", True),
        BranchDefinition(DEFECT, "The directory, limit, cursor, or OAuth connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_POST_COMMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_POST_COMMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Reddit returned top-level comments; the page can be empty.", False),
        BranchDefinition(POST_UNAVAILABLE, "The post is missing or unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "Reddit rejected the comment read.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned malformed or oversized comment data.", True),
        BranchDefinition(DEFECT, "The post ID, limit, or OAuth connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_POST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_POST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Reddit returned the selected post.", False),
        BranchDefinition(MISSING, "Reddit returned no post for the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Reddit conclusively rejected the read or app access.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned malformed or oversized post JSON.", True),
        BranchDefinition(DEFECT, "The ID, username, or OAuth credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBREDDIT_POSTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBREDDIT_POSTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Reddit returned one bounded page of posts; the page may be empty.", False),
        BranchDefinition(SUBREDDIT_UNAVAILABLE, "Reddit reports the subreddit missing, banned, private, quarantined, or otherwise closed to the account.", True),
        BranchDefinition(PROVIDER_REJECTED, "Reddit conclusively rejected the listing or app access.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned a malformed or oversized listing.", True),
        BranchDefinition(DEFECT, "The subreddit, sort, time window, limit, cursor, username, or OAuth credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_POSTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_POSTS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Reddit returned one bounded page of matching posts; the page may be empty.", False),
        BranchDefinition(SUBREDDIT_UNAVAILABLE, "Reddit reports the subreddit that restricts the search missing, banned, private, quarantined, or otherwise closed to the account.", True),
        BranchDefinition(PROVIDER_REJECTED, "Reddit conclusively rejected the search or app access.", True),
        BranchDefinition(INVALID_RESPONSE, "Reddit returned malformed or oversized search results.", True),
        BranchDefinition(DEFECT, "The query, subreddit, sort, time window, limit, cursor, username, or OAuth credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
