# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ASSIGN_ISSUE_DEFINITION, CREATE_ORGANIZATION_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_RELEASE_DEFINITION, CREATE_TEAM_DEFINITION, DELETE_ISSUE_DEFINITION, DELETE_PROJECT_DEFINITION, DELETE_RELEASE_DEFINITION, DELETE_TEAM_DEFINITION, GET_ISSUE_DEFINITION, GET_ISSUE_EVENT_DEFINITION, GET_ORGANIZATION_DEFINITION, GET_PROJECT_DEFINITION, GET_PROJECT_EVENT_DEFINITION, GET_RELEASE_DEFINITION, GET_TEAM_DEFINITION, LIST_ISSUES_DEFINITION, LIST_ISSUE_EVENTS_DEFINITION, LIST_ORGANIZATIONS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_EVENTS_DEFINITION, LIST_RELEASES_DEFINITION, LIST_TEAMS_DEFINITION, RENAME_PROJECT_DEFINITION, UPDATE_ISSUE_DEFINITION, UPDATE_ISSUE_STATUS_DEFINITION, UPDATE_ORGANIZATION_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_RELEASE_DEFINITION, UPDATE_TEAM_DEFINITION
from ..models import AssignIssueInput, CreateOrganizationInput, CreateProjectInput, CreateReleaseInput, CreateTeamInput, DeleteIssueInput, DeleteProjectInput, DeleteReleaseInput, DeleteTeamInput, DeletedIssue, DeletedProject, DeletedRelease, DeletedTeam, GetIssueEventInput, GetIssueInput, GetOrganizationInput, GetProjectEventInput, GetProjectInput, GetReleaseInput, GetTeamInput, Issue, IssueEvent, IssueEventPage, IssuePage, ListIssueEventsInput, ListIssuesInput, ListOrganizationsInput, ListProjectEventsInput, ListProjectsInput, ListReleasesInput, ListTeamsInput, Organization, OrganizationPage, Project, ProjectPage, Release, ReleasePage, RenameProjectInput, Team, TeamPage, UpdateIssueInput, UpdateIssueStatusInput, UpdateOrganizationInput, UpdateProjectInput, UpdateReleaseInput, UpdateTeamInput

class Connection:

    __slots__ = ('_create_team', '_get_team', '_list_teams', '_update_team', '_delete_team', '_create_release', '_get_release', '_list_releases', '_update_release', '_delete_release', '_create_project', '_assign_issue', '_delete_issue', '_rename_project', '_delete_project', '_list_issues', '_get_issue', '_update_issue_status', '_list_issue_events', '_get_issue_event', '_list_projects', '_get_project', '_list_organizations', '_create_organization', '_get_organization', '_update_organization', '_update_issue', '_update_project', '_list_project_events', '_get_project_event', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_team: Mutation[CreateTeamInput, Team],
        get_team: Query[GetTeamInput, Team],
        list_teams: Query[ListTeamsInput, TeamPage],
        update_team: Mutation[UpdateTeamInput, Team],
        delete_team: Mutation[DeleteTeamInput, DeletedTeam],
        create_release: Mutation[CreateReleaseInput, Release],
        get_release: Query[GetReleaseInput, Release],
        list_releases: Query[ListReleasesInput, ReleasePage],
        update_release: Mutation[UpdateReleaseInput, Release],
        delete_release: Mutation[DeleteReleaseInput, DeletedRelease],
        create_project: Mutation[CreateProjectInput, Project],
        assign_issue: Mutation[AssignIssueInput, Issue],
        delete_issue: Mutation[DeleteIssueInput, DeletedIssue],
        rename_project: Mutation[RenameProjectInput, Project],
        delete_project: Mutation[DeleteProjectInput, DeletedProject],
        list_issues: Query[ListIssuesInput, IssuePage],
        get_issue: Query[GetIssueInput, Issue],
        update_issue_status: Mutation[UpdateIssueStatusInput, Issue],
        list_issue_events: Query[ListIssueEventsInput, IssueEventPage],
        get_issue_event: Query[GetIssueEventInput, IssueEvent],
        list_projects: Query[ListProjectsInput, ProjectPage],
        get_project: Query[GetProjectInput, Project],
        list_organizations: Query[ListOrganizationsInput, OrganizationPage],
        create_organization: Mutation[CreateOrganizationInput, Organization],
        get_organization: Query[GetOrganizationInput, Organization],
        update_organization: Mutation[UpdateOrganizationInput, Organization],
        update_issue: Mutation[UpdateIssueInput, Issue],
        update_project: Mutation[UpdateProjectInput, Project],
        list_project_events: Query[ListProjectEventsInput, IssueEventPage],
        get_project_event: Query[GetProjectEventInput, IssueEvent],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_team is None or get_team is None or list_teams is None or update_team is None or delete_team is None or create_release is None or get_release is None or list_releases is None or update_release is None or delete_release is None or create_project is None or assign_issue is None or delete_issue is None or rename_project is None or delete_project is None or list_issues is None or get_issue is None or update_issue_status is None or list_issue_events is None or get_issue_event is None or list_projects is None or get_project is None or list_organizations is None or create_organization is None or get_organization is None or update_organization is None or update_issue is None or update_project is None or list_project_events is None or get_project_event is None:
            raise ValueError("Sentry connection provider and operations are required")
        if create_team.definition().operation != CREATE_TEAM_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if get_team.definition().operation != GET_TEAM_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if list_teams.definition().operation != LIST_TEAMS_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if update_team.definition().operation != UPDATE_TEAM_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if delete_team.definition().operation != DELETE_TEAM_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if create_release.definition().operation != CREATE_RELEASE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if get_release.definition().operation != GET_RELEASE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if list_releases.definition().operation != LIST_RELEASES_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if update_release.definition().operation != UPDATE_RELEASE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if delete_release.definition().operation != DELETE_RELEASE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if create_project.definition().operation != CREATE_PROJECT_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if assign_issue.definition().operation != ASSIGN_ISSUE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if delete_issue.definition().operation != DELETE_ISSUE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if rename_project.definition().operation != RENAME_PROJECT_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if delete_project.definition().operation != DELETE_PROJECT_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if list_issues.definition().operation != LIST_ISSUES_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if get_issue.definition().operation != GET_ISSUE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if update_issue_status.definition().operation != UPDATE_ISSUE_STATUS_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if list_issue_events.definition().operation != LIST_ISSUE_EVENTS_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if get_issue_event.definition().operation != GET_ISSUE_EVENT_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if list_organizations.definition().operation != LIST_ORGANIZATIONS_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if create_organization.definition().operation != CREATE_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if get_organization.definition().operation != GET_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if update_organization.definition().operation != UPDATE_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if update_issue.definition().operation != UPDATE_ISSUE_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if update_project.definition().operation != UPDATE_PROJECT_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if list_project_events.definition().operation != LIST_PROJECT_EVENTS_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        if get_project_event.definition().operation != GET_PROJECT_EVENT_DEFINITION.operation:
            raise ValueError("Sentry connection operation identity differs")
        self.reference = reference
        self._create_team = create_team
        self._get_team = get_team
        self._list_teams = list_teams
        self._update_team = update_team
        self._delete_team = delete_team
        self._create_release = create_release
        self._get_release = get_release
        self._list_releases = list_releases
        self._update_release = update_release
        self._delete_release = delete_release
        self._create_project = create_project
        self._assign_issue = assign_issue
        self._delete_issue = delete_issue
        self._rename_project = rename_project
        self._delete_project = delete_project
        self._list_issues = list_issues
        self._get_issue = get_issue
        self._update_issue_status = update_issue_status
        self._list_issue_events = list_issue_events
        self._get_issue_event = get_issue_event
        self._list_projects = list_projects
        self._get_project = get_project
        self._list_organizations = list_organizations
        self._create_organization = create_organization
        self._get_organization = get_organization
        self._update_organization = update_organization
        self._update_issue = update_issue
        self._update_project = update_project
        self._list_project_events = list_project_events
        self._get_project_event = get_project_event
        self._client = client

    def create_team(self) -> Mutation[CreateTeamInput, Team]:
        return self._create_team

    def get_team(self) -> Query[GetTeamInput, Team]:
        return self._get_team

    def list_teams(self) -> Query[ListTeamsInput, TeamPage]:
        return self._list_teams

    def update_team(self) -> Mutation[UpdateTeamInput, Team]:
        return self._update_team

    def delete_team(self) -> Mutation[DeleteTeamInput, DeletedTeam]:
        return self._delete_team

    def create_release(self) -> Mutation[CreateReleaseInput, Release]:
        return self._create_release

    def get_release(self) -> Query[GetReleaseInput, Release]:
        return self._get_release

    def list_releases(self) -> Query[ListReleasesInput, ReleasePage]:
        return self._list_releases

    def update_release(self) -> Mutation[UpdateReleaseInput, Release]:
        return self._update_release

    def delete_release(self) -> Mutation[DeleteReleaseInput, DeletedRelease]:
        return self._delete_release

    def create_project(self) -> Mutation[CreateProjectInput, Project]:
        return self._create_project

    def assign_issue(self) -> Mutation[AssignIssueInput, Issue]:
        return self._assign_issue

    def delete_issue(self) -> Mutation[DeleteIssueInput, DeletedIssue]:
        return self._delete_issue

    def rename_project(self) -> Mutation[RenameProjectInput, Project]:
        return self._rename_project

    def delete_project(self) -> Mutation[DeleteProjectInput, DeletedProject]:
        return self._delete_project

    def list_issues(self) -> Query[ListIssuesInput, IssuePage]:
        return self._list_issues

    def get_issue(self) -> Query[GetIssueInput, Issue]:
        return self._get_issue

    def update_issue_status(self) -> Mutation[UpdateIssueStatusInput, Issue]:
        return self._update_issue_status

    def list_issue_events(self) -> Query[ListIssueEventsInput, IssueEventPage]:
        return self._list_issue_events

    def get_issue_event(self) -> Query[GetIssueEventInput, IssueEvent]:
        return self._get_issue_event

    def list_projects(self) -> Query[ListProjectsInput, ProjectPage]:
        return self._list_projects

    def get_project(self) -> Query[GetProjectInput, Project]:
        return self._get_project

    def list_organizations(self) -> Query[ListOrganizationsInput, OrganizationPage]:
        return self._list_organizations

    def create_organization(self) -> Mutation[CreateOrganizationInput, Organization]:
        return self._create_organization

    def get_organization(self) -> Query[GetOrganizationInput, Organization]:
        return self._get_organization

    def update_organization(self) -> Mutation[UpdateOrganizationInput, Organization]:
        return self._update_organization

    def update_issue(self) -> Mutation[UpdateIssueInput, Issue]:
        return self._update_issue

    def update_project(self) -> Mutation[UpdateProjectInput, Project]:
        return self._update_project

    def list_project_events(self) -> Query[ListProjectEventsInput, IssueEventPage]:
        return self._list_project_events

    def get_project_event(self) -> Query[GetProjectEventInput, IssueEvent]:
        return self._get_project_event

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "sentry.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Sentry connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.sentry.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Sentry client is required")
    return Connection(reference, client.create_team(), client.get_team(), client.list_teams(), client.update_team(), client.delete_team(), client.create_release(), client.get_release(), client.list_releases(), client.update_release(), client.delete_release(), client.create_project(), client.assign_issue(), client.delete_issue(), client.rename_project(), client.delete_project(), client.list_issues(), client.get_issue(), client.update_issue_status(), client.list_issue_events(), client.get_issue_event(), client.list_projects(), client.get_project(), client.list_organizations(), client.create_organization(), client.get_organization(), client.update_organization(), client.update_issue(), client.update_project(), client.list_project_events(), client.get_project_event(), client)

setattr(new_connection, '__module__', 'dex_connectors.sentry.connection')


def new_connection_with_operations(
    create_team: Mutation[CreateTeamInput, Team],
    get_team: Query[GetTeamInput, Team],
    list_teams: Query[ListTeamsInput, TeamPage],
    update_team: Mutation[UpdateTeamInput, Team],
    delete_team: Mutation[DeleteTeamInput, DeletedTeam],
    create_release: Mutation[CreateReleaseInput, Release],
    get_release: Query[GetReleaseInput, Release],
    list_releases: Query[ListReleasesInput, ReleasePage],
    update_release: Mutation[UpdateReleaseInput, Release],
    delete_release: Mutation[DeleteReleaseInput, DeletedRelease],
    create_project: Mutation[CreateProjectInput, Project],
    assign_issue: Mutation[AssignIssueInput, Issue],
    delete_issue: Mutation[DeleteIssueInput, DeletedIssue],
    rename_project: Mutation[RenameProjectInput, Project],
    delete_project: Mutation[DeleteProjectInput, DeletedProject],
    list_issues: Query[ListIssuesInput, IssuePage],
    get_issue: Query[GetIssueInput, Issue],
    update_issue_status: Mutation[UpdateIssueStatusInput, Issue],
    list_issue_events: Query[ListIssueEventsInput, IssueEventPage],
    get_issue_event: Query[GetIssueEventInput, IssueEvent],
    list_projects: Query[ListProjectsInput, ProjectPage],
    get_project: Query[GetProjectInput, Project],
    list_organizations: Query[ListOrganizationsInput, OrganizationPage],
    create_organization: Mutation[CreateOrganizationInput, Organization],
    get_organization: Query[GetOrganizationInput, Organization],
    update_organization: Mutation[UpdateOrganizationInput, Organization],
    update_issue: Mutation[UpdateIssueInput, Issue],
    update_project: Mutation[UpdateProjectInput, Project],
    list_project_events: Query[ListProjectEventsInput, IssueEventPage],
    get_project_event: Query[GetProjectEventInput, IssueEvent],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_team, get_team, list_teams, update_team, delete_team, create_release, get_release, list_releases, update_release, delete_release, create_project, assign_issue, delete_issue, rename_project, delete_project, list_issues, get_issue, update_issue_status, list_issue_events, get_issue_event, list_projects, get_project, list_organizations, create_organization, get_organization, update_organization, update_issue, update_project, list_project_events, get_project_event)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.sentry.connection')


class CredentialMaterialError(ValueError):
    "Stored Sentry credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Sentry stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Sentry stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Sentry credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Sentry credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Sentry connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Sentry project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Sentry project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.sentry.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Sentry configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Sentry configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Sentry configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Sentry configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
