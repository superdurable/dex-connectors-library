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
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "github"
PROVIDER = "github"
GET_AUTHENTICATED_PROFILE_OPERATION_ID = "getAuthenticatedProfile"
LIST_PUBLIC_REPOSITORIES_OPERATION_ID = "listPublicRepositories"
LIST_MERGED_PULL_REQUESTS_OPERATION_ID = "listMergedPullRequests"
LIST_PULL_REQUEST_FILES_OPERATION_ID = "listPullRequestFiles"
LIST_RELEASES_OPERATION_ID = "listReleases"
LIST_COMMITS_OPERATION_ID = "listCommits"
LIST_ISSUES_OPERATION_ID = "listIssues"
CREATE_ISSUE_OPERATION_ID = "createIssue"
SET_ISSUE_STATE_OPERATION_ID = "setIssueState"
REPLACE_ISSUE_LABELS_OPERATION_ID = "replaceIssueLabels"
CREATE_ISSUE_COMMENT_OPERATION_ID = "createIssueComment"
AUTHORIZATION_REVOKED = "authorizationRevoked"
CREATED = "created"
DEFECT = "defect"
INSUFFICIENT_SCOPE = "insufficientScope"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROFILE_LOADED = "profileLoaded"
PROVIDER_REJECTED = "providerRejected"
REPLACED = "replaced"
REPOSITORIES_LOADED = "repositoriesLoaded"
UNCERTAIN = "uncertain"
UPDATED = "updated"
VERIFIED_EMAIL_REQUIRED = "verifiedEmailRequired"

GET_AUTHENTICATED_PROFILE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_AUTHENTICATED_PROFILE_OPERATION_ID),
    (
        BranchDefinition(PROFILE_LOADED, "The authenticated profile and primary verified email were loaded.", False),
        BranchDefinition(VERIFIED_EMAIL_REQUIRED, "A primary verified email was not available.", True),
        BranchDefinition(INSUFFICIENT_SCOPE, "The OAuth grant does not match the required scopes.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked.", True),
        BranchDefinition(NOT_FOUND, "The authenticated account was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the profile query.", True),
        BranchDefinition(INVALID_RESPONSE, "GitHub returned an invalid or oversized profile response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PUBLIC_REPOSITORIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PUBLIC_REPOSITORIES_OPERATION_ID),
    (
        BranchDefinition(REPOSITORIES_LOADED, "Public repositories were loaded and bounded.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The OAuth grant does not match the required scopes.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked.", True),
        BranchDefinition(NOT_FOUND, "The requested GitHub account was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the repository query.", True),
        BranchDefinition(INVALID_RESPONSE, "GitHub returned an invalid or oversized repository response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_MERGED_PULL_REQUESTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_MERGED_PULL_REQUESTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One bounded page of merged pull requests was loaded.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The OAuth grant does not match the required scopes.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked.", True),
        BranchDefinition(NOT_FOUND, "The requested GitHub resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the search, including a repository it cannot search.", True),
        BranchDefinition(INVALID_RESPONSE, "GitHub returned an invalid or oversized search response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
)

LIST_PULL_REQUEST_FILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PULL_REQUEST_FILES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One bounded page of changed files was loaded.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The OAuth grant does not match the required scopes.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked.", True),
        BranchDefinition(NOT_FOUND, "The repository or pull request was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the changed-file query.", True),
        BranchDefinition(INVALID_RESPONSE, "GitHub returned an invalid or oversized changed-file response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
)

LIST_RELEASES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RELEASES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One bounded page of releases was loaded, possibly empty.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The OAuth grant does not match the required scopes.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked.", True),
        BranchDefinition(NOT_FOUND, "The repository was not found or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the releases query.", True),
        BranchDefinition(INVALID_RESPONSE, "GitHub returned an invalid or oversized releases response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
)

LIST_COMMITS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COMMITS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One bounded page of commits was loaded; an empty repository has no commits.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The OAuth grant does not match the required scopes.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked.", True),
        BranchDefinition(NOT_FOUND, "The repository or starting ref was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the commit query.", True),
        BranchDefinition(INVALID_RESPONSE, "GitHub returned an invalid or oversized commit response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
)

LIST_ISSUES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ISSUES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One bounded page of issues was loaded, possibly empty.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The OAuth grant does not match the scopes of the connection's authorization method.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked.", True),
        BranchDefinition(NOT_FOUND, "The repository was not found or the connection cannot read it, such as a private repository on a github-oauth connection.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the issue query, such as a repository with issues disabled.", True),
        BranchDefinition(INVALID_RESPONSE, "GitHub returned an invalid or oversized issue response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
)

CREATE_ISSUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ISSUE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "GitHub created the issue, or an earlier attempt of this Step already had and read-back found it.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The connection uses neither the github-oauth-repository nor the github-oauth-projects method, or GitHub forbade the write, such as an archived repository, missing issue access, or an organization's OAuth App restriction; nothing was created.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked; nothing was created.", True),
        BranchDefinition(NOT_FOUND, "The repository was not found or the connection cannot reach it; nothing was created.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the issue, such as a repository with issues disabled or an invalid assignee; nothing was created.", True),
        BranchDefinition(UNCERTAIN, "The issue may exist but read-back could not confirm it after the send cap was reached; the Value echoes the requested repository and title for reconciliation.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SET_ISSUE_STATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_ISSUE_STATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "GitHub set the issue to the requested state, or it already had that state and reason.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The connection uses neither the github-oauth-repository nor the github-oauth-projects method, or GitHub forbade the write, such as an archived repository, missing issue access, or an organization's OAuth App restriction; the issue is unchanged.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked; the issue is unchanged.", True),
        BranchDefinition(NOT_FOUND, "The repository or issue was not found, or the connection cannot reach it; nothing was changed.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the update, such as an issue that was deleted, a repository with issues disabled, or a state reason GitHub refuses; the issue is unchanged.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: an invalid or oversized issue after an accepted update now retries, because sending the same state again is safe.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REPLACE_ISSUE_LABELS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REPLACE_ISSUE_LABELS_OPERATION_ID),
    (
        BranchDefinition(REPLACED, "The issue now carries exactly the requested labels, as GitHub reported them.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The connection uses neither the github-oauth-repository nor the github-oauth-projects method, or GitHub forbade the write, such as an archived repository, an account without push access, or an organization's OAuth App restriction; the labels are unchanged.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked; the labels are unchanged.", True),
        BranchDefinition(NOT_FOUND, "The repository or issue was not found, or the connection cannot reach it; nothing was changed.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the labels, such as an issue that was deleted or an invalid label name; the labels are unchanged.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: an invalid or oversized label list after an accepted replacement now retries, because sending the same set again is safe.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_ISSUE_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ISSUE_COMMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "GitHub created the comment, or an earlier attempt of this Step already had and read-back found it.", False),
        BranchDefinition(INSUFFICIENT_SCOPE, "The connection uses neither the github-oauth-repository nor the github-oauth-projects method, or GitHub forbade the write, such as an archived repository, a locked issue, or an organization's OAuth App restriction; nothing was created.", True),
        BranchDefinition(AUTHORIZATION_REVOKED, "The OAuth grant is invalid or revoked; nothing was created.", True),
        BranchDefinition(NOT_FOUND, "The repository or issue was not found or the connection cannot reach it; nothing was created.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitHub conclusively rejected the comment, such as an issue that was deleted or a body GitHub refuses; nothing was created.", True),
        BranchDefinition(UNCERTAIN, "The comment may exist but read-back could not confirm it after the send cap was reached; the Value echoes the requested issue number for reconciliation.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 0, timedelta(seconds=3900)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
