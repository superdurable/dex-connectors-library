# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bind GitHub operations to application and Dex project connections."""

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import CredentialMaterialError as CredentialMaterialError
from ._generated.connection import decode_credentials as decode_credentials
from ._generated.connection import decode_shared_credentials as decode_shared_credentials
from ._generated.connection import encode_credentials as encode_credentials
from ._generated.connection import is_credential_material_error as is_credential_material_error
from ._generated.connection import new_project_connection as _project_connection
from .client import Client
from .models import (
    AuthenticatedProfile,
    CommitPage,
    CreatedIssue,
    CreatedIssueComment,
    CreateIssueCommentInput,
    CreateIssueInput,
    GetAuthenticatedProfileInput,
    IssuePage,
    ListCommitsInput,
    ListIssuesInput,
    ListMergedPullRequestsInput,
    ListPublicRepositoriesInput,
    ListPullRequestFilesInput,
    ListReleasesInput,
    MergedPullRequestPage,
    PublicRepositories,
    PullRequestFilePage,
    ReleasePage,
    ReplacedIssueLabels,
    ReplaceIssueLabelsInput,
    SetIssueStateInput,
    UpdatedIssueState,
)


class Connection(_GeneratedConnection):
    """Bind the six original Queries and optional issue operations to a named connection."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        get_authenticated_profile: Query[GetAuthenticatedProfileInput, AuthenticatedProfile],
        list_public_repositories: Query[ListPublicRepositoriesInput, PublicRepositories],
        list_merged_pull_requests: Query[ListMergedPullRequestsInput, MergedPullRequestPage],
        list_pull_request_files: Query[ListPullRequestFilesInput, PullRequestFilePage],
        list_releases: Query[ListReleasesInput, ReleasePage],
        list_commits: Query[ListCommitsInput, CommitPage],
        client: Client | None = None,
        *,
        list_issues: Query[ListIssuesInput, IssuePage] | None = None,
        set_issue_state: Mutation[SetIssueStateInput, UpdatedIssueState] | None = None,
        create_issue: Mutation[CreateIssueInput, CreatedIssue] | None = None,
        create_issue_comment: Mutation[CreateIssueCommentInput, CreatedIssueComment] | None = None,
        replace_issue_labels: Mutation[ReplaceIssueLabelsInput, ReplacedIssueLabels] | None = None,
    ) -> None:
        """Retain legacy positional bindings and accept issue operations by keyword."""
        reference.validate()
        if reference.provider != definitions.CONNECTOR_ID:
            raise ValueError("GitHub connection requires the github provider")
        for operation, definition in (
            (get_authenticated_profile, definitions.GET_AUTHENTICATED_PROFILE_DEFINITION),
            (list_public_repositories, definitions.LIST_PUBLIC_REPOSITORIES_DEFINITION),
            (list_merged_pull_requests, definitions.LIST_MERGED_PULL_REQUESTS_DEFINITION),
            (list_pull_request_files, definitions.LIST_PULL_REQUEST_FILES_DEFINITION),
            (list_releases, definitions.LIST_RELEASES_DEFINITION),
            (list_commits, definitions.LIST_COMMITS_DEFINITION),
        ):
            if operation is None or operation.definition().operation != definition.operation:
                raise ValueError(f"GitHub connection requires {definition.operation.operation_id}")
        self._get_authenticated_profile = get_authenticated_profile
        self._list_public_repositories = list_public_repositories
        self._list_merged_pull_requests = list_merged_pull_requests
        self._list_pull_request_files = list_pull_request_files
        self._list_releases = list_releases
        self._list_commits = list_commits
        if list_issues is not None:
            if list_issues.definition().operation != definitions.LIST_ISSUES_DEFINITION.operation:
                raise ValueError("GitHub connection requires list_issues")
            self._list_issues = list_issues
        if set_issue_state is not None:
            if set_issue_state.definition().operation != definitions.SET_ISSUE_STATE_DEFINITION.operation:
                raise ValueError("GitHub connection requires set_issue_state")
            self._set_issue_state = set_issue_state
        if replace_issue_labels is not None:
            if (
                replace_issue_labels.definition().operation
                != definitions.REPLACE_ISSUE_LABELS_DEFINITION.operation
            ):
                raise ValueError("GitHub connection requires replace_issue_labels")
            self._replace_issue_labels = replace_issue_labels
        if create_issue is not None:
            if create_issue.definition().operation != definitions.CREATE_ISSUE_DEFINITION.operation:
                raise ValueError("GitHub connection requires create_issue")
            self._create_issue = create_issue
        if create_issue_comment is not None:
            if (
                create_issue_comment.definition().operation
                != definitions.CREATE_ISSUE_COMMENT_DEFINITION.operation
            ):
                raise ValueError("GitHub connection requires create_issue_comment")
            self._create_issue_comment = create_issue_comment
        self.reference = reference
        self._client = client

    def list_issues(self) -> Query[ListIssuesInput, IssuePage]:
        """Return the bound operation or raise ValueError if the caller omitted it."""
        if not hasattr(self, "_list_issues"):
            raise ValueError("list_issues is not bound to this GitHub connection")
        return super().list_issues()

    def set_issue_state(self) -> Mutation[SetIssueStateInput, UpdatedIssueState]:
        """Return the bound operation or raise ValueError if the caller omitted it."""
        if not hasattr(self, "_set_issue_state"):
            raise ValueError("set_issue_state is not bound to this GitHub connection")
        return super().set_issue_state()

    def replace_issue_labels(self) -> Mutation[ReplaceIssueLabelsInput, ReplacedIssueLabels]:
        """Return the bound operation or raise ValueError if the caller omitted it."""
        if not hasattr(self, "_replace_issue_labels"):
            raise ValueError("replace_issue_labels is not bound to this GitHub connection")
        return super().replace_issue_labels()

    def create_issue(self) -> Mutation[CreateIssueInput, CreatedIssue]:
        """Return the bound creation operation or raise ValueError if omitted."""
        if not hasattr(self, "_create_issue"):
            raise ValueError("create_issue is not bound to this GitHub connection")
        return super().create_issue()

    def create_issue_comment(self) -> Mutation[CreateIssueCommentInput, CreatedIssueComment]:
        """Return the bound creation operation or raise ValueError if omitted."""
        if not hasattr(self, "_create_issue_comment"):
            raise ValueError("create_issue_comment is not bound to this GitHub connection")
        return super().create_issue_comment()


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind the client operations and close its transport when the connection closes."""
    if client is None:
        raise ValueError("GitHub client is required")
    return Connection(
        reference,
        client.get_authenticated_profile(),
        client.list_public_repositories(),
        client.list_merged_pull_requests(),
        client.list_pull_request_files(),
        client.list_releases(),
        client.list_commits(),
        client,
        list_issues=client.list_issues(),
        set_issue_state=client.set_issue_state(),
        create_issue=client.create_issue(),
        create_issue_comment=client.create_issue_comment(),
        replace_issue_labels=client.replace_issue_labels(),
    )


def new_connection_with_operations(
    get_authenticated_profile: Query[GetAuthenticatedProfileInput, AuthenticatedProfile],
    list_public_repositories: Query[ListPublicRepositoriesInput, PublicRepositories],
    list_merged_pull_requests: Query[ListMergedPullRequestsInput, MergedPullRequestPage],
    list_pull_request_files: Query[ListPullRequestFilesInput, PullRequestFilePage],
    list_releases: Query[ListReleasesInput, ReleasePage],
    list_commits: Query[ListCommitsInput, CommitPage],
    reference: ConnectionRef,
    *,
    list_issues: Query[ListIssuesInput, IssuePage] | None = None,
    set_issue_state: Mutation[SetIssueStateInput, UpdatedIssueState] | None = None,
    create_issue: Mutation[CreateIssueInput, CreatedIssue] | None = None,
    create_issue_comment: Mutation[CreateIssueCommentInput, CreatedIssueComment] | None = None,
    replace_issue_labels: Mutation[ReplaceIssueLabelsInput, ReplacedIssueLabels] | None = None,
) -> Connection:
    """Bind injected operations while retaining the six-Query positional signature."""
    return Connection(
        reference,
        get_authenticated_profile,
        list_public_repositories,
        list_merged_pull_requests,
        list_pull_request_files,
        list_releases,
        list_commits,
        list_issues=list_issues,
        set_issue_state=set_issue_state,
        create_issue=create_issue,
        create_issue_comment=create_issue_comment,
        replace_issue_labels=replace_issue_labels,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load the project connection, including its refreshable credential source and transport."""
    bound = _project_connection(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.get_authenticated_profile(),
        bound.list_public_repositories(),
        bound.list_merged_pull_requests(),
        bound.list_pull_request_files(),
        bound.list_releases(),
        bound.list_commits(),
        bound._client,
        list_issues=bound.list_issues(),
        set_issue_state=bound.set_issue_state(),
        create_issue=bound.create_issue(),
        create_issue_comment=bound.create_issue_comment(),
        replace_issue_labels=bound.replace_issue_labels(),
    )
