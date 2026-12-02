# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_BRANCH_DEFINITION, CREATE_PULL_REQUEST_COMMENT_DEFINITION, CREATE_PULL_REQUEST_DEFINITION, CREATE_REPOSITORY_DEFINITION, DECLINE_PULL_REQUEST_DEFINITION, DELETE_BRANCH_DEFINITION, DELETE_PULL_REQUEST_COMMENT_DEFINITION, DELETE_REPOSITORY_DEFINITION, GET_BRANCH_DEFINITION, GET_PULL_REQUEST_COMMENT_DEFINITION, GET_PULL_REQUEST_DEFINITION, GET_REPOSITORY_DEFINITION, LIST_BRANCHES_DEFINITION, LIST_PULL_REQUESTS_DEFINITION, LIST_PULL_REQUEST_COMMENTS_DEFINITION, LIST_REPOSITORIES_DEFINITION, MERGE_PULL_REQUEST_DEFINITION, RESOLVE_PULL_REQUEST_COMMENT_DEFINITION, UNRESOLVE_PULL_REQUEST_COMMENT_DEFINITION, UPDATE_PULL_REQUEST_COMMENT_DEFINITION, UPDATE_PULL_REQUEST_TITLE_DEFINITION, UPDATE_REPOSITORY_DEFINITION
from ..models import Branch, BranchPage, BranchRefInput, CreateBranchInput, CreatePullRequestCommentInput, CreatePullRequestInput, CreateRepositoryInput, DeleteRepositoryInput, DeletedBranch, DeletedPullRequestComment, DeletedRepository, GetPullRequestInput, GetRepositoryInput, ListBranchesInput, ListPullRequestsInput, ListRepositoriesInput, PullRequest, PullRequestActionInput, PullRequestComment, PullRequestCommentIDInput, PullRequestCommentPage, PullRequestPage, Repository, RepositoryPage, UpdatePullRequestCommentInput, UpdatePullRequestTitleInput, UpdateRepositoryInput

class Connection:

    __slots__ = ('_list_branches', '_get_branch', '_create_branch', '_delete_branch', '_list_pull_request_comments', '_get_pull_request_comment', '_create_pull_request_comment', '_update_pull_request_comment', '_delete_pull_request_comment', '_resolve_pull_request_comment', '_unresolve_pull_request_comment', '_create_pull_request', '_merge_pull_request', '_decline_pull_request', '_create_repository', '_update_repository', '_delete_repository', '_get_repository', '_get_pull_request', '_update_pull_request_title', '_list_repositories', '_list_pull_requests', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_branches: Query[ListBranchesInput, BranchPage],
        get_branch: Query[BranchRefInput, Branch],
        create_branch: Mutation[CreateBranchInput, Branch],
        delete_branch: Mutation[BranchRefInput, DeletedBranch],
        list_pull_request_comments: Query[PullRequestActionInput, PullRequestCommentPage],
        get_pull_request_comment: Query[PullRequestCommentIDInput, PullRequestComment],
        create_pull_request_comment: Mutation[CreatePullRequestCommentInput, PullRequestComment],
        update_pull_request_comment: Mutation[UpdatePullRequestCommentInput, PullRequestComment],
        delete_pull_request_comment: Mutation[PullRequestCommentIDInput, DeletedPullRequestComment],
        resolve_pull_request_comment: Mutation[PullRequestCommentIDInput, PullRequestComment],
        unresolve_pull_request_comment: Mutation[PullRequestCommentIDInput, PullRequestComment],
        create_pull_request: Mutation[CreatePullRequestInput, PullRequest],
        merge_pull_request: Mutation[PullRequestActionInput, PullRequest],
        decline_pull_request: Mutation[PullRequestActionInput, PullRequest],
        create_repository: Mutation[CreateRepositoryInput, Repository],
        update_repository: Mutation[UpdateRepositoryInput, Repository],
        delete_repository: Mutation[DeleteRepositoryInput, DeletedRepository],
        get_repository: Query[GetRepositoryInput, Repository],
        get_pull_request: Query[GetPullRequestInput, PullRequest],
        update_pull_request_title: Mutation[UpdatePullRequestTitleInput, PullRequest],
        list_repositories: Query[ListRepositoriesInput, RepositoryPage],
        list_pull_requests: Query[ListPullRequestsInput, PullRequestPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_branches is None or get_branch is None or create_branch is None or delete_branch is None or list_pull_request_comments is None or get_pull_request_comment is None or create_pull_request_comment is None or update_pull_request_comment is None or delete_pull_request_comment is None or resolve_pull_request_comment is None or unresolve_pull_request_comment is None or create_pull_request is None or merge_pull_request is None or decline_pull_request is None or create_repository is None or update_repository is None or delete_repository is None or get_repository is None or get_pull_request is None or update_pull_request_title is None or list_repositories is None or list_pull_requests is None:
            raise ValueError("Bitbucket connection provider and operations are required")
        if list_branches.definition().operation != LIST_BRANCHES_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if get_branch.definition().operation != GET_BRANCH_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if create_branch.definition().operation != CREATE_BRANCH_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if delete_branch.definition().operation != DELETE_BRANCH_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if list_pull_request_comments.definition().operation != LIST_PULL_REQUEST_COMMENTS_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if get_pull_request_comment.definition().operation != GET_PULL_REQUEST_COMMENT_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if create_pull_request_comment.definition().operation != CREATE_PULL_REQUEST_COMMENT_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if update_pull_request_comment.definition().operation != UPDATE_PULL_REQUEST_COMMENT_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if delete_pull_request_comment.definition().operation != DELETE_PULL_REQUEST_COMMENT_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if resolve_pull_request_comment.definition().operation != RESOLVE_PULL_REQUEST_COMMENT_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if unresolve_pull_request_comment.definition().operation != UNRESOLVE_PULL_REQUEST_COMMENT_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if create_pull_request.definition().operation != CREATE_PULL_REQUEST_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if merge_pull_request.definition().operation != MERGE_PULL_REQUEST_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if decline_pull_request.definition().operation != DECLINE_PULL_REQUEST_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if create_repository.definition().operation != CREATE_REPOSITORY_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if update_repository.definition().operation != UPDATE_REPOSITORY_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if delete_repository.definition().operation != DELETE_REPOSITORY_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if get_repository.definition().operation != GET_REPOSITORY_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if get_pull_request.definition().operation != GET_PULL_REQUEST_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if update_pull_request_title.definition().operation != UPDATE_PULL_REQUEST_TITLE_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if list_repositories.definition().operation != LIST_REPOSITORIES_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        if list_pull_requests.definition().operation != LIST_PULL_REQUESTS_DEFINITION.operation:
            raise ValueError("Bitbucket connection operation identity differs")
        self.reference = reference
        self._list_branches = list_branches
        self._get_branch = get_branch
        self._create_branch = create_branch
        self._delete_branch = delete_branch
        self._list_pull_request_comments = list_pull_request_comments
        self._get_pull_request_comment = get_pull_request_comment
        self._create_pull_request_comment = create_pull_request_comment
        self._update_pull_request_comment = update_pull_request_comment
        self._delete_pull_request_comment = delete_pull_request_comment
        self._resolve_pull_request_comment = resolve_pull_request_comment
        self._unresolve_pull_request_comment = unresolve_pull_request_comment
        self._create_pull_request = create_pull_request
        self._merge_pull_request = merge_pull_request
        self._decline_pull_request = decline_pull_request
        self._create_repository = create_repository
        self._update_repository = update_repository
        self._delete_repository = delete_repository
        self._get_repository = get_repository
        self._get_pull_request = get_pull_request
        self._update_pull_request_title = update_pull_request_title
        self._list_repositories = list_repositories
        self._list_pull_requests = list_pull_requests
        self._client = client

    def list_branches(self) -> Query[ListBranchesInput, BranchPage]:
        return self._list_branches

    def get_branch(self) -> Query[BranchRefInput, Branch]:
        return self._get_branch

    def create_branch(self) -> Mutation[CreateBranchInput, Branch]:
        return self._create_branch

    def delete_branch(self) -> Mutation[BranchRefInput, DeletedBranch]:
        return self._delete_branch

    def list_pull_request_comments(self) -> Query[PullRequestActionInput, PullRequestCommentPage]:
        return self._list_pull_request_comments

    def get_pull_request_comment(self) -> Query[PullRequestCommentIDInput, PullRequestComment]:
        return self._get_pull_request_comment

    def create_pull_request_comment(self) -> Mutation[CreatePullRequestCommentInput, PullRequestComment]:
        return self._create_pull_request_comment

    def update_pull_request_comment(self) -> Mutation[UpdatePullRequestCommentInput, PullRequestComment]:
        return self._update_pull_request_comment

    def delete_pull_request_comment(self) -> Mutation[PullRequestCommentIDInput, DeletedPullRequestComment]:
        return self._delete_pull_request_comment

    def resolve_pull_request_comment(self) -> Mutation[PullRequestCommentIDInput, PullRequestComment]:
        return self._resolve_pull_request_comment

    def unresolve_pull_request_comment(self) -> Mutation[PullRequestCommentIDInput, PullRequestComment]:
        return self._unresolve_pull_request_comment

    def create_pull_request(self) -> Mutation[CreatePullRequestInput, PullRequest]:
        return self._create_pull_request

    def merge_pull_request(self) -> Mutation[PullRequestActionInput, PullRequest]:
        return self._merge_pull_request

    def decline_pull_request(self) -> Mutation[PullRequestActionInput, PullRequest]:
        return self._decline_pull_request

    def create_repository(self) -> Mutation[CreateRepositoryInput, Repository]:
        return self._create_repository

    def update_repository(self) -> Mutation[UpdateRepositoryInput, Repository]:
        return self._update_repository

    def delete_repository(self) -> Mutation[DeleteRepositoryInput, DeletedRepository]:
        return self._delete_repository

    def get_repository(self) -> Query[GetRepositoryInput, Repository]:
        return self._get_repository

    def get_pull_request(self) -> Query[GetPullRequestInput, PullRequest]:
        return self._get_pull_request

    def update_pull_request_title(self) -> Mutation[UpdatePullRequestTitleInput, PullRequest]:
        return self._update_pull_request_title

    def list_repositories(self) -> Query[ListRepositoriesInput, RepositoryPage]:
        return self._list_repositories

    def list_pull_requests(self) -> Query[ListPullRequestsInput, PullRequestPage]:
        return self._list_pull_requests

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "atlassian_bitbucket.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Bitbucket connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.atlassian_bitbucket.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Bitbucket client is required")
    return Connection(reference, client.list_branches(), client.get_branch(), client.create_branch(), client.delete_branch(), client.list_pull_request_comments(), client.get_pull_request_comment(), client.create_pull_request_comment(), client.update_pull_request_comment(), client.delete_pull_request_comment(), client.resolve_pull_request_comment(), client.unresolve_pull_request_comment(), client.create_pull_request(), client.merge_pull_request(), client.decline_pull_request(), client.create_repository(), client.update_repository(), client.delete_repository(), client.get_repository(), client.get_pull_request(), client.update_pull_request_title(), client.list_repositories(), client.list_pull_requests(), client)

setattr(new_connection, '__module__', 'dex_connectors.atlassian_bitbucket.connection')


def new_connection_with_operations(
    list_branches: Query[ListBranchesInput, BranchPage],
    get_branch: Query[BranchRefInput, Branch],
    create_branch: Mutation[CreateBranchInput, Branch],
    delete_branch: Mutation[BranchRefInput, DeletedBranch],
    list_pull_request_comments: Query[PullRequestActionInput, PullRequestCommentPage],
    get_pull_request_comment: Query[PullRequestCommentIDInput, PullRequestComment],
    create_pull_request_comment: Mutation[CreatePullRequestCommentInput, PullRequestComment],
    update_pull_request_comment: Mutation[UpdatePullRequestCommentInput, PullRequestComment],
    delete_pull_request_comment: Mutation[PullRequestCommentIDInput, DeletedPullRequestComment],
    resolve_pull_request_comment: Mutation[PullRequestCommentIDInput, PullRequestComment],
    unresolve_pull_request_comment: Mutation[PullRequestCommentIDInput, PullRequestComment],
    create_pull_request: Mutation[CreatePullRequestInput, PullRequest],
    merge_pull_request: Mutation[PullRequestActionInput, PullRequest],
    decline_pull_request: Mutation[PullRequestActionInput, PullRequest],
    create_repository: Mutation[CreateRepositoryInput, Repository],
    update_repository: Mutation[UpdateRepositoryInput, Repository],
    delete_repository: Mutation[DeleteRepositoryInput, DeletedRepository],
    get_repository: Query[GetRepositoryInput, Repository],
    get_pull_request: Query[GetPullRequestInput, PullRequest],
    update_pull_request_title: Mutation[UpdatePullRequestTitleInput, PullRequest],
    list_repositories: Query[ListRepositoriesInput, RepositoryPage],
    list_pull_requests: Query[ListPullRequestsInput, PullRequestPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_branches, get_branch, create_branch, delete_branch, list_pull_request_comments, get_pull_request_comment, create_pull_request_comment, update_pull_request_comment, delete_pull_request_comment, resolve_pull_request_comment, unresolve_pull_request_comment, create_pull_request, merge_pull_request, decline_pull_request, create_repository, update_repository, delete_repository, get_repository, get_pull_request, update_pull_request_title, list_repositories, list_pull_requests)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.atlassian_bitbucket.connection')


class CredentialMaterialError(ValueError):
    "Stored Bitbucket credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Bitbucket stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("Bitbucket stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Bitbucket credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Bitbucket credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Bitbucket connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Bitbucket project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Bitbucket project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.atlassian_bitbucket.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Bitbucket configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Bitbucket configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Bitbucket configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Bitbucket configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
