# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_ISSUE_COMMENT_DEFINITION, CREATE_ISSUE_DEFINITION, CREATE_RELEASE_DEFINITION, DELETE_ISSUE_DEFINITION, DELETE_RELEASE_DEFINITION, EDIT_ISSUE_DEFINITION, GET_ISSUE_DEFINITION, GET_PROJECT_DEFINITION, GET_RELEASE_DEFINITION, LIST_ISSUES_DEFINITION, LIST_RELEASES_DEFINITION, LIST_REPOSITORY_TREE_DEFINITION, LIST_USER_PROJECTS_DEFINITION, LOCK_ISSUE_DEFINITION, UPDATE_ISSUE_LABELS_DEFINITION, UPDATE_RELEASE_DEFINITION
from ..models import CreateIssueCommentInput, CreateIssueInput, CreateReleaseInput, DeleteIssueOutput, DeleteReleaseOutput, EditIssueInput, GetIssueInput, GetProjectInput, GetReleaseInput, Issue, IssueComment, IssuesPage, ListIssuesInput, ListReleasesInput, ListRepositoryTreeInput, ListUserProjectsInput, Project, Release, ReleasesPage, RepositoryTreePage, UpdateIssueLabelsInput, UpdateReleaseInput, UserProjectsPage

class Connection:

    __slots__ = ('_create_issue', '_create_issue_comment', '_get_issue', '_edit_issue', '_lock_issue', '_delete_issue', '_get_project', '_list_issues', '_update_issue_labels', '_create_release', '_get_release', '_list_releases', '_update_release', '_delete_release', '_list_repository_tree', '_list_user_projects', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_issue: Mutation[CreateIssueInput, Issue],
        create_issue_comment: Mutation[CreateIssueCommentInput, IssueComment],
        get_issue: Query[GetIssueInput, Issue],
        edit_issue: Mutation[EditIssueInput, Issue],
        lock_issue: Mutation[GetIssueInput, Issue],
        delete_issue: Mutation[GetIssueInput, DeleteIssueOutput],
        get_project: Query[GetProjectInput, Project],
        list_issues: Query[ListIssuesInput, IssuesPage],
        update_issue_labels: Mutation[UpdateIssueLabelsInput, Issue],
        create_release: Mutation[CreateReleaseInput, Release],
        get_release: Query[GetReleaseInput, Release],
        list_releases: Query[ListReleasesInput, ReleasesPage],
        update_release: Mutation[UpdateReleaseInput, Release],
        delete_release: Mutation[GetReleaseInput, DeleteReleaseOutput],
        list_repository_tree: Query[ListRepositoryTreeInput, RepositoryTreePage],
        list_user_projects: Query[ListUserProjectsInput, UserProjectsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_issue is None or create_issue_comment is None or get_issue is None or edit_issue is None or lock_issue is None or delete_issue is None or get_project is None or list_issues is None or update_issue_labels is None or create_release is None or get_release is None or list_releases is None or update_release is None or delete_release is None or list_repository_tree is None or list_user_projects is None:
            raise ValueError("GitLab connection provider and operations are required")
        if create_issue.definition().operation != CREATE_ISSUE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if create_issue_comment.definition().operation != CREATE_ISSUE_COMMENT_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if get_issue.definition().operation != GET_ISSUE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if edit_issue.definition().operation != EDIT_ISSUE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if lock_issue.definition().operation != LOCK_ISSUE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if delete_issue.definition().operation != DELETE_ISSUE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if list_issues.definition().operation != LIST_ISSUES_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if update_issue_labels.definition().operation != UPDATE_ISSUE_LABELS_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if create_release.definition().operation != CREATE_RELEASE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if get_release.definition().operation != GET_RELEASE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if list_releases.definition().operation != LIST_RELEASES_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if update_release.definition().operation != UPDATE_RELEASE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if delete_release.definition().operation != DELETE_RELEASE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if list_repository_tree.definition().operation != LIST_REPOSITORY_TREE_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        if list_user_projects.definition().operation != LIST_USER_PROJECTS_DEFINITION.operation:
            raise ValueError("GitLab connection operation identity differs")
        self.reference = reference
        self._create_issue = create_issue
        self._create_issue_comment = create_issue_comment
        self._get_issue = get_issue
        self._edit_issue = edit_issue
        self._lock_issue = lock_issue
        self._delete_issue = delete_issue
        self._get_project = get_project
        self._list_issues = list_issues
        self._update_issue_labels = update_issue_labels
        self._create_release = create_release
        self._get_release = get_release
        self._list_releases = list_releases
        self._update_release = update_release
        self._delete_release = delete_release
        self._list_repository_tree = list_repository_tree
        self._list_user_projects = list_user_projects
        self._client = client

    def create_issue(self) -> Mutation[CreateIssueInput, Issue]:
        return self._create_issue

    def create_issue_comment(self) -> Mutation[CreateIssueCommentInput, IssueComment]:
        return self._create_issue_comment

    def get_issue(self) -> Query[GetIssueInput, Issue]:
        return self._get_issue

    def edit_issue(self) -> Mutation[EditIssueInput, Issue]:
        return self._edit_issue

    def lock_issue(self) -> Mutation[GetIssueInput, Issue]:
        return self._lock_issue

    def delete_issue(self) -> Mutation[GetIssueInput, DeleteIssueOutput]:
        return self._delete_issue

    def get_project(self) -> Query[GetProjectInput, Project]:
        return self._get_project

    def list_issues(self) -> Query[ListIssuesInput, IssuesPage]:
        return self._list_issues

    def update_issue_labels(self) -> Mutation[UpdateIssueLabelsInput, Issue]:
        return self._update_issue_labels

    def create_release(self) -> Mutation[CreateReleaseInput, Release]:
        return self._create_release

    def get_release(self) -> Query[GetReleaseInput, Release]:
        return self._get_release

    def list_releases(self) -> Query[ListReleasesInput, ReleasesPage]:
        return self._list_releases

    def update_release(self) -> Mutation[UpdateReleaseInput, Release]:
        return self._update_release

    def delete_release(self) -> Mutation[GetReleaseInput, DeleteReleaseOutput]:
        return self._delete_release

    def list_repository_tree(self) -> Query[ListRepositoryTreeInput, RepositoryTreePage]:
        return self._list_repository_tree

    def list_user_projects(self) -> Query[ListUserProjectsInput, UserProjectsPage]:
        return self._list_user_projects

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "gitlab.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("GitLab connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.gitlab.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("GitLab client is required")
    return Connection(reference, client.create_issue(), client.create_issue_comment(), client.get_issue(), client.edit_issue(), client.lock_issue(), client.delete_issue(), client.get_project(), client.list_issues(), client.update_issue_labels(), client.create_release(), client.get_release(), client.list_releases(), client.update_release(), client.delete_release(), client.list_repository_tree(), client.list_user_projects(), client)

setattr(new_connection, '__module__', 'dex_connectors.gitlab.connection')


def new_connection_with_operations(
    create_issue: Mutation[CreateIssueInput, Issue],
    create_issue_comment: Mutation[CreateIssueCommentInput, IssueComment],
    get_issue: Query[GetIssueInput, Issue],
    edit_issue: Mutation[EditIssueInput, Issue],
    lock_issue: Mutation[GetIssueInput, Issue],
    delete_issue: Mutation[GetIssueInput, DeleteIssueOutput],
    get_project: Query[GetProjectInput, Project],
    list_issues: Query[ListIssuesInput, IssuesPage],
    update_issue_labels: Mutation[UpdateIssueLabelsInput, Issue],
    create_release: Mutation[CreateReleaseInput, Release],
    get_release: Query[GetReleaseInput, Release],
    list_releases: Query[ListReleasesInput, ReleasesPage],
    update_release: Mutation[UpdateReleaseInput, Release],
    delete_release: Mutation[GetReleaseInput, DeleteReleaseOutput],
    list_repository_tree: Query[ListRepositoryTreeInput, RepositoryTreePage],
    list_user_projects: Query[ListUserProjectsInput, UserProjectsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_issue, create_issue_comment, get_issue, edit_issue, lock_issue, delete_issue, get_project, list_issues, update_issue_labels, create_release, get_release, list_releases, update_release, delete_release, list_repository_tree, list_user_projects)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.gitlab.connection')


class CredentialMaterialError(ValueError):
    "Stored GitLab credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("GitLab stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("GitLab stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("GitLab credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("GitLab credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("GitLab connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("GitLab project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("GitLab project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.gitlab.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("GitLab configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("GitLab configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("GitLab configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("GitLab configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
