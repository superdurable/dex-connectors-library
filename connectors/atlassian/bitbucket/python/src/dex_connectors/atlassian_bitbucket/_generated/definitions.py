# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    TriggerDefinition,
    TriggerRef,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "bitbucket"
PROVIDER = "bitbucket"
LIST_BRANCHES_OPERATION_ID = "listBranches"
GET_BRANCH_OPERATION_ID = "getBranch"
CREATE_BRANCH_OPERATION_ID = "createBranch"
DELETE_BRANCH_OPERATION_ID = "deleteBranch"
LIST_PULL_REQUEST_COMMENTS_OPERATION_ID = "listPullRequestComments"
GET_PULL_REQUEST_COMMENT_OPERATION_ID = "getPullRequestComment"
CREATE_PULL_REQUEST_COMMENT_OPERATION_ID = "createPullRequestComment"
UPDATE_PULL_REQUEST_COMMENT_OPERATION_ID = "updatePullRequestComment"
DELETE_PULL_REQUEST_COMMENT_OPERATION_ID = "deletePullRequestComment"
RESOLVE_PULL_REQUEST_COMMENT_OPERATION_ID = "resolvePullRequestComment"
UNRESOLVE_PULL_REQUEST_COMMENT_OPERATION_ID = "unresolvePullRequestComment"
CREATE_PULL_REQUEST_OPERATION_ID = "createPullRequest"
MERGE_PULL_REQUEST_OPERATION_ID = "mergePullRequest"
DECLINE_PULL_REQUEST_OPERATION_ID = "declinePullRequest"
CREATE_REPOSITORY_OPERATION_ID = "createRepository"
UPDATE_REPOSITORY_OPERATION_ID = "updateRepository"
DELETE_REPOSITORY_OPERATION_ID = "deleteRepository"
GET_REPOSITORY_OPERATION_ID = "getRepository"
GET_PULL_REQUEST_OPERATION_ID = "getPullRequest"
UPDATE_PULL_REQUEST_TITLE_OPERATION_ID = "updatePullRequestTitle"
LIST_REPOSITORIES_OPERATION_ID = "listRepositories"
LIST_PULL_REQUESTS_OPERATION_ID = "listPullRequests"
CREATED = "created"
DECLINED = "declined"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MERGED = "merged"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
RESOLVED = "resolved"
UNCERTAIN = "uncertain"
UNRESOLVED = "unresolved"
UPDATED = "updated"

LIST_BRANCHES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BRANCHES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Bitbucket returned the requested branch state.", False),
        BranchDefinition(NOT_FOUND, "The repository or branch was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the branch request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_BRANCH_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BRANCH_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Bitbucket returned the requested branch state.", False),
        BranchDefinition(NOT_FOUND, "The repository or branch was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the branch request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_BRANCH_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_BRANCH_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Bitbucket returned the requested branch state.", False),
        BranchDefinition(NOT_FOUND, "The repository or branch was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the branch request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_BRANCH_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_BRANCH_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Bitbucket returned the requested branch state.", False),
        BranchDefinition(NOT_FOUND, "The repository or branch was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the branch request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_PULL_REQUEST_COMMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PULL_REQUEST_COMMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Bitbucket returned the requested comment state.", False),
        BranchDefinition(NOT_FOUND, "The pull request or comment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the comment request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PULL_REQUEST_COMMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PULL_REQUEST_COMMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Bitbucket returned the requested comment state.", False),
        BranchDefinition(NOT_FOUND, "The pull request or comment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the comment request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_PULL_REQUEST_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PULL_REQUEST_COMMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Bitbucket returned the requested comment state.", False),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the comment request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "An earlier comment create could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_PULL_REQUEST_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PULL_REQUEST_COMMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Bitbucket returned the requested comment state.", False),
        BranchDefinition(NOT_FOUND, "The pull request or comment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the comment request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PULL_REQUEST_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PULL_REQUEST_COMMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Bitbucket returned the requested comment state.", False),
        BranchDefinition(NOT_FOUND, "The pull request or comment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the comment request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

RESOLVE_PULL_REQUEST_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RESOLVE_PULL_REQUEST_COMMENT_OPERATION_ID),
    (
        BranchDefinition(RESOLVED, "Bitbucket returned the requested comment state.", False),
        BranchDefinition(NOT_FOUND, "The pull request or comment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the comment request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNRESOLVE_PULL_REQUEST_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNRESOLVE_PULL_REQUEST_COMMENT_OPERATION_ID),
    (
        BranchDefinition(UNRESOLVED, "Bitbucket returned the requested comment state.", False),
        BranchDefinition(NOT_FOUND, "The pull request or comment was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket rejected the comment request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_PULL_REQUEST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PULL_REQUEST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Bitbucket created the pull request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "An earlier creation could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

MERGE_PULL_REQUEST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, MERGE_PULL_REQUEST_OPERATION_ID),
    (
        BranchDefinition(MERGED, "Bitbucket returned a merged pull request.", False),
        BranchDefinition(NOT_FOUND, "The pull request does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected merging.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DECLINE_PULL_REQUEST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DECLINE_PULL_REQUEST_OPERATION_ID),
    (
        BranchDefinition(DECLINED, "Bitbucket returned a declined pull request.", False),
        BranchDefinition(NOT_FOUND, "The pull request does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected declining.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_REPOSITORY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_REPOSITORY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Bitbucket returned the requested repository state.", False),
        BranchDefinition(NOT_FOUND, "The repository does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected the repository request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local repository input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_REPOSITORY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_REPOSITORY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Bitbucket returned the requested repository state.", False),
        BranchDefinition(NOT_FOUND, "The repository does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected the repository request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local repository input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_REPOSITORY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_REPOSITORY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Bitbucket returned the requested repository state.", False),
        BranchDefinition(NOT_FOUND, "The repository does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected the repository request.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local repository input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_REPOSITORY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_REPOSITORY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Bitbucket returned the repository.", False),
        BranchDefinition(NOT_FOUND, "The repository does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PULL_REQUEST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PULL_REQUEST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Bitbucket returned the pull request.", False),
        BranchDefinition(NOT_FOUND, "The pull request does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_PULL_REQUEST_TITLE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PULL_REQUEST_TITLE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Bitbucket returned the pull request with the new title.", False),
        BranchDefinition(NOT_FOUND, "The pull request does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Bitbucket conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Bitbucket returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_REPOSITORIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_REPOSITORIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List repositories owned by a Bitbucket workspace.", False),
        BranchDefinition(NOT_FOUND, "The requested resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PULL_REQUESTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PULL_REQUESTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List pull requests for a Bitbucket repository.", False),
        BranchDefinition(NOT_FOUND, "The requested resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

REPOSITORY_EVENT_RECEIVED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="repositoryEventReceived"),
    description="Receive HMAC-verified repository or workspace webhooks as identifier-only events.",
)
