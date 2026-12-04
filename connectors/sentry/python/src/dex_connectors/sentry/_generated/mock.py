# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AssignIssueInput, CreateOrganizationInput, CreateProjectInput, CreateReleaseInput, CreateTeamInput, DeleteIssueInput, DeleteProjectInput, DeleteReleaseInput, DeleteTeamInput, DeletedIssue, DeletedProject, DeletedRelease, DeletedTeam, GetIssueEventInput, GetIssueInput, GetOrganizationInput, GetProjectEventInput, GetProjectInput, GetReleaseInput, GetTeamInput, Issue, IssueEvent, IssueEventPage, IssuePage, ListIssueEventsInput, ListIssuesInput, ListOrganizationsInput, ListProjectEventsInput, ListProjectsInput, ListReleasesInput, ListTeamsInput, Organization, OrganizationPage, Project, ProjectPage, Release, ReleasePage, ReleaseProject, RenameProjectInput, Team, TeamPage, UpdateIssueInput, UpdateIssueStatusInput, UpdateOrganizationInput, UpdateProjectInput, UpdateReleaseInput, UpdateTeamInput
from .definitions import CONNECTOR_ID, ASSIGNED, ASSIGN_ISSUE_DEFINITION, CREATED, CREATE_ORGANIZATION_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_RELEASE_DEFINITION, CREATE_TEAM_DEFINITION, DEFECT, DELETED, DELETE_ISSUE_DEFINITION, DELETE_PROJECT_DEFINITION, DELETE_RELEASE_DEFINITION, DELETE_TEAM_DEFINITION, FOUND, GET_ISSUE_DEFINITION, GET_ISSUE_EVENT_DEFINITION, GET_ORGANIZATION_DEFINITION, GET_PROJECT_DEFINITION, GET_PROJECT_EVENT_DEFINITION, GET_RELEASE_DEFINITION, GET_TEAM_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ISSUES_DEFINITION, LIST_ISSUE_EVENTS_DEFINITION, LIST_ORGANIZATIONS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_EVENTS_DEFINITION, LIST_RELEASES_DEFINITION, LIST_TEAMS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RENAMED, RENAME_PROJECT_DEFINITION, UNCERTAIN, UPDATED, UPDATE_ISSUE_DEFINITION, UPDATE_ISSUE_STATUS_DEFINITION, UPDATE_ORGANIZATION_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_RELEASE_DEFINITION, UPDATE_TEAM_DEFINITION

def create_team_created(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_team_created, '__module__', "dex_connectors.sentry.sentrymock")

def create_team_provider_rejected(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_team_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def create_team_defect(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_team_defect, '__module__', "dex_connectors.sentry.sentrymock")

def create_team_uncertain(value: Team, failure: Failure) -> Case[Team]:
    return Case.uncertain(value, failure)

setattr(create_team_uncertain, '__module__', "dex_connectors.sentry.sentrymock")

def create_team_retry(failure: Failure, after_seconds: float = 0) -> Case[Team]:
    return Case.retry(failure, after_seconds)

setattr(create_team_retry, '__module__', "dex_connectors.sentry.sentrymock")

def create_team_default() -> Case[Team]:
    return Case.branch_result(CREATED, Team(id='51', slug='core', name='Core'))

setattr(create_team_default, '__module__', "dex_connectors.sentry.sentrymock")

def get_team_found(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_team_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_team_not_found(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_team_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_team_provider_rejected(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_team_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def get_team_invalid_response(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_team_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def get_team_defect(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_team_defect, '__module__', "dex_connectors.sentry.sentrymock")

def get_team_retry(failure: Failure, after_seconds: float = 0) -> Case[Team]:
    return Case.retry(failure, after_seconds)

setattr(get_team_retry, '__module__', "dex_connectors.sentry.sentrymock")

def get_team_default() -> Case[Team]:
    return Case.branch_result(FOUND, Team(id='51', slug='core', name='Core'))

setattr(get_team_default, '__module__', "dex_connectors.sentry.sentrymock")

def list_teams_listed(value: TeamPage, failure: Failure | None = None) -> Case[TeamPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_teams_listed, '__module__', "dex_connectors.sentry.sentrymock")

def list_teams_provider_rejected(value: TeamPage, failure: Failure | None = None) -> Case[TeamPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_teams_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def list_teams_invalid_response(value: TeamPage, failure: Failure | None = None) -> Case[TeamPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_teams_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def list_teams_defect(value: TeamPage, failure: Failure | None = None) -> Case[TeamPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_teams_defect, '__module__', "dex_connectors.sentry.sentrymock")

def list_teams_retry(failure: Failure, after_seconds: float = 0) -> Case[TeamPage]:
    return Case.retry(failure, after_seconds)

setattr(list_teams_retry, '__module__', "dex_connectors.sentry.sentrymock")

def list_teams_default() -> Case[TeamPage]:
    return Case.branch_result(LISTED, TeamPage(teams=(Team(id='51', slug='core', name='Core'),)))

setattr(list_teams_default, '__module__', "dex_connectors.sentry.sentrymock")

def update_team_updated(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_team_updated, '__module__', "dex_connectors.sentry.sentrymock")

def update_team_not_found(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_team_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def update_team_provider_rejected(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_team_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def update_team_invalid_response(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_team_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def update_team_defect(value: Team, failure: Failure | None = None) -> Case[Team]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_team_defect, '__module__', "dex_connectors.sentry.sentrymock")

def update_team_retry(failure: Failure, after_seconds: float = 0) -> Case[Team]:
    return Case.retry(failure, after_seconds)

setattr(update_team_retry, '__module__', "dex_connectors.sentry.sentrymock")

def update_team_default() -> Case[Team]:
    return Case.branch_result(UPDATED, Team(id='51', slug='core-platform', name='Core Platform'))

setattr(update_team_default, '__module__', "dex_connectors.sentry.sentrymock")

def delete_team_deleted(value: DeletedTeam, failure: Failure | None = None) -> Case[DeletedTeam]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_team_deleted, '__module__', "dex_connectors.sentry.sentrymock")

def delete_team_not_found(value: DeletedTeam, failure: Failure | None = None) -> Case[DeletedTeam]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_team_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def delete_team_provider_rejected(value: DeletedTeam, failure: Failure | None = None) -> Case[DeletedTeam]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_team_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def delete_team_invalid_response(value: DeletedTeam, failure: Failure | None = None) -> Case[DeletedTeam]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_team_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def delete_team_defect(value: DeletedTeam, failure: Failure | None = None) -> Case[DeletedTeam]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_team_defect, '__module__', "dex_connectors.sentry.sentrymock")

def delete_team_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTeam]:
    return Case.retry(failure, after_seconds)

setattr(delete_team_retry, '__module__', "dex_connectors.sentry.sentrymock")

def delete_team_default() -> Case[DeletedTeam]:
    return Case.branch_result(DELETED, DeletedTeam(slug='core'))

setattr(delete_team_default, '__module__', "dex_connectors.sentry.sentrymock")

def create_release_created(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_release_created, '__module__', "dex_connectors.sentry.sentrymock")

def create_release_provider_rejected(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_release_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def create_release_defect(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_release_defect, '__module__', "dex_connectors.sentry.sentrymock")

def create_release_uncertain(value: Release, failure: Failure) -> Case[Release]:
    return Case.uncertain(value, failure)

setattr(create_release_uncertain, '__module__', "dex_connectors.sentry.sentrymock")

def create_release_retry(failure: Failure, after_seconds: float = 0) -> Case[Release]:
    return Case.retry(failure, after_seconds)

setattr(create_release_retry, '__module__', "dex_connectors.sentry.sentrymock")

def create_release_default() -> Case[Release]:
    return Case.branch_result(CREATED, Release(version='app@1.0.0', status='open'))

setattr(create_release_default, '__module__', "dex_connectors.sentry.sentrymock")

def get_release_found(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_release_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_release_not_found(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_release_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_release_provider_rejected(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_release_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def get_release_invalid_response(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_release_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def get_release_defect(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_release_defect, '__module__', "dex_connectors.sentry.sentrymock")

def get_release_retry(failure: Failure, after_seconds: float = 0) -> Case[Release]:
    return Case.retry(failure, after_seconds)

setattr(get_release_retry, '__module__', "dex_connectors.sentry.sentrymock")

def get_release_default() -> Case[Release]:
    return Case.branch_result(FOUND, Release(version='app@1.0.0', status='open'))

setattr(get_release_default, '__module__', "dex_connectors.sentry.sentrymock")

def list_releases_listed(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_releases_listed, '__module__', "dex_connectors.sentry.sentrymock")

def list_releases_provider_rejected(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_releases_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def list_releases_invalid_response(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_releases_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def list_releases_defect(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_releases_defect, '__module__', "dex_connectors.sentry.sentrymock")

def list_releases_retry(failure: Failure, after_seconds: float = 0) -> Case[ReleasePage]:
    return Case.retry(failure, after_seconds)

setattr(list_releases_retry, '__module__', "dex_connectors.sentry.sentrymock")

def list_releases_default() -> Case[ReleasePage]:
    return Case.branch_result(LISTED, ReleasePage(releases=(Release(version='app@1.0.0', status='open'),)))

setattr(list_releases_default, '__module__', "dex_connectors.sentry.sentrymock")

def update_release_updated(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_release_updated, '__module__', "dex_connectors.sentry.sentrymock")

def update_release_not_found(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_release_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def update_release_provider_rejected(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_release_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def update_release_invalid_response(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_release_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def update_release_defect(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_release_defect, '__module__', "dex_connectors.sentry.sentrymock")

def update_release_retry(failure: Failure, after_seconds: float = 0) -> Case[Release]:
    return Case.retry(failure, after_seconds)

setattr(update_release_retry, '__module__', "dex_connectors.sentry.sentrymock")

def update_release_default() -> Case[Release]:
    return Case.branch_result(UPDATED, Release(version='app@1.0.0', status='archived'))

setattr(update_release_default, '__module__', "dex_connectors.sentry.sentrymock")

def delete_release_deleted(value: DeletedRelease, failure: Failure | None = None) -> Case[DeletedRelease]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_release_deleted, '__module__', "dex_connectors.sentry.sentrymock")

def delete_release_not_found(value: DeletedRelease, failure: Failure | None = None) -> Case[DeletedRelease]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_release_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def delete_release_provider_rejected(value: DeletedRelease, failure: Failure | None = None) -> Case[DeletedRelease]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_release_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def delete_release_invalid_response(value: DeletedRelease, failure: Failure | None = None) -> Case[DeletedRelease]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_release_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def delete_release_defect(value: DeletedRelease, failure: Failure | None = None) -> Case[DeletedRelease]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_release_defect, '__module__', "dex_connectors.sentry.sentrymock")

def delete_release_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedRelease]:
    return Case.retry(failure, after_seconds)

setattr(delete_release_retry, '__module__', "dex_connectors.sentry.sentrymock")

def delete_release_default() -> Case[DeletedRelease]:
    return Case.branch_result(DELETED, DeletedRelease(version='app@1.0.0'))

setattr(delete_release_default, '__module__', "dex_connectors.sentry.sentrymock")

def create_project_created(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_project_created, '__module__', "dex_connectors.sentry.sentrymock")

def create_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_project_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def create_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_project_defect, '__module__', "dex_connectors.sentry.sentrymock")

def create_project_uncertain(value: Project, failure: Failure) -> Case[Project]:
    return Case.uncertain(value, failure)

setattr(create_project_uncertain, '__module__', "dex_connectors.sentry.sentrymock")

def create_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(create_project_retry, '__module__', "dex_connectors.sentry.sentrymock")

def create_project_default() -> Case[Project]:
    return Case.branch_result(CREATED, Project(id='43', slug='app', name='Application'))

setattr(create_project_default, '__module__', "dex_connectors.sentry.sentrymock")

def assign_issue_assigned(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(ASSIGNED, value, failure)

setattr(assign_issue_assigned, '__module__', "dex_connectors.sentry.sentrymock")

def assign_issue_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(assign_issue_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def assign_issue_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(assign_issue_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def assign_issue_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(assign_issue_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def assign_issue_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(assign_issue_defect, '__module__', "dex_connectors.sentry.sentrymock")

def assign_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(assign_issue_retry, '__module__', "dex_connectors.sentry.sentrymock")

def assign_issue_default() -> Case[Issue]:
    return Case.branch_result(ASSIGNED, Issue(id='42', short_id='APP-42', title='Example', status='unresolved'))

setattr(assign_issue_default, '__module__', "dex_connectors.sentry.sentrymock")

def delete_issue_deleted(value: DeletedIssue, failure: Failure | None = None) -> Case[DeletedIssue]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_issue_deleted, '__module__', "dex_connectors.sentry.sentrymock")

def delete_issue_not_found(value: DeletedIssue, failure: Failure | None = None) -> Case[DeletedIssue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_issue_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def delete_issue_provider_rejected(value: DeletedIssue, failure: Failure | None = None) -> Case[DeletedIssue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_issue_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def delete_issue_invalid_response(value: DeletedIssue, failure: Failure | None = None) -> Case[DeletedIssue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_issue_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def delete_issue_defect(value: DeletedIssue, failure: Failure | None = None) -> Case[DeletedIssue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_issue_defect, '__module__', "dex_connectors.sentry.sentrymock")

def delete_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedIssue]:
    return Case.retry(failure, after_seconds)

setattr(delete_issue_retry, '__module__', "dex_connectors.sentry.sentrymock")

def delete_issue_default() -> Case[DeletedIssue]:
    return Case.branch_result(DELETED, DeletedIssue(id='42'))

setattr(delete_issue_default, '__module__', "dex_connectors.sentry.sentrymock")

def rename_project_renamed(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(RENAMED, value, failure)

setattr(rename_project_renamed, '__module__', "dex_connectors.sentry.sentrymock")

def rename_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(rename_project_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def rename_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(rename_project_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def rename_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(rename_project_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def rename_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(rename_project_defect, '__module__', "dex_connectors.sentry.sentrymock")

def rename_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(rename_project_retry, '__module__', "dex_connectors.sentry.sentrymock")

def rename_project_default() -> Case[Project]:
    return Case.branch_result(RENAMED, Project(id='43', slug='app', name='New name'))

setattr(rename_project_default, '__module__', "dex_connectors.sentry.sentrymock")

def delete_project_deleted(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_project_deleted, '__module__', "dex_connectors.sentry.sentrymock")

def delete_project_not_found(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_project_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def delete_project_provider_rejected(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_project_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def delete_project_invalid_response(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_project_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def delete_project_defect(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_project_defect, '__module__', "dex_connectors.sentry.sentrymock")

def delete_project_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedProject]:
    return Case.retry(failure, after_seconds)

setattr(delete_project_retry, '__module__', "dex_connectors.sentry.sentrymock")

def delete_project_default() -> Case[DeletedProject]:
    return Case.branch_result(DELETED, DeletedProject(slug='app'))

setattr(delete_project_default, '__module__', "dex_connectors.sentry.sentrymock")

def list_issues_listed(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_issues_listed, '__module__', "dex_connectors.sentry.sentrymock")

def list_issues_provider_rejected(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_issues_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def list_issues_invalid_response(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_issues_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def list_issues_defect(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_issues_defect, '__module__', "dex_connectors.sentry.sentrymock")

def list_issues_retry(failure: Failure, after_seconds: float = 0) -> Case[IssuePage]:
    return Case.retry(failure, after_seconds)

setattr(list_issues_retry, '__module__', "dex_connectors.sentry.sentrymock")

def list_issues_default() -> Case[IssuePage]:
    return Case.branch_result(LISTED, IssuePage(issues=(Issue(id='123', short_id='APP-1', title='ExampleError', status='unresolved'),)))

setattr(list_issues_default, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_issue_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_issue_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_issue_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_issue_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_issue_defect, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(get_issue_retry, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_default() -> Case[Issue]:
    return Case.branch_result(FOUND, Issue(id='123', short_id='APP-1', title='ExampleError', status='unresolved'))

setattr(get_issue_default, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_status_updated(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_issue_status_updated, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_status_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_issue_status_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_status_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_issue_status_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_status_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_issue_status_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_status_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_issue_status_defect, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_status_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(update_issue_status_retry, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_status_default() -> Case[Issue]:
    return Case.branch_result(UPDATED, Issue(id='123', short_id='APP-1', title='ExampleError', status='resolved'))

setattr(update_issue_status_default, '__module__', "dex_connectors.sentry.sentrymock")

def list_issue_events_listed(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_issue_events_listed, '__module__', "dex_connectors.sentry.sentrymock")

def list_issue_events_provider_rejected(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_issue_events_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def list_issue_events_invalid_response(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_issue_events_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def list_issue_events_defect(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_issue_events_defect, '__module__', "dex_connectors.sentry.sentrymock")

def list_issue_events_retry(failure: Failure, after_seconds: float = 0) -> Case[IssueEventPage]:
    return Case.retry(failure, after_seconds)

setattr(list_issue_events_retry, '__module__', "dex_connectors.sentry.sentrymock")

def list_issue_events_default() -> Case[IssueEventPage]:
    return Case.branch_result(LISTED, IssueEventPage(events=(IssueEvent(id='event-1', title='ExampleError'),)))

setattr(list_issue_events_default, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_event_found(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_issue_event_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_event_not_found(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_issue_event_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_event_provider_rejected(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_issue_event_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_event_invalid_response(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_issue_event_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_event_defect(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_issue_event_defect, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_event_retry(failure: Failure, after_seconds: float = 0) -> Case[IssueEvent]:
    return Case.retry(failure, after_seconds)

setattr(get_issue_event_retry, '__module__', "dex_connectors.sentry.sentrymock")

def get_issue_event_default() -> Case[IssueEvent]:
    return Case.branch_result(FOUND, IssueEvent(id='event-1', title='ExampleError'))

setattr(get_issue_event_default, '__module__', "dex_connectors.sentry.sentrymock")

def list_projects_listed(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_projects_listed, '__module__', "dex_connectors.sentry.sentrymock")

def list_projects_provider_rejected(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_projects_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def list_projects_invalid_response(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_projects_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def list_projects_defect(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_projects_defect, '__module__', "dex_connectors.sentry.sentrymock")

def list_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectPage]:
    return Case.retry(failure, after_seconds)

setattr(list_projects_retry, '__module__', "dex_connectors.sentry.sentrymock")

def list_projects_default() -> Case[ProjectPage]:
    return Case.branch_result(LISTED, ProjectPage(projects=(Project(id='456', slug='example', name='Example'),)))

setattr(list_projects_default, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_default() -> Case[Project]:
    return Case.branch_result(FOUND, Project(id='456', slug='example', name='Example'))

setattr(get_project_default, '__module__', "dex_connectors.sentry.sentrymock")

def list_organizations_listed(value: OrganizationPage, failure: Failure | None = None) -> Case[OrganizationPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_organizations_listed, '__module__', "dex_connectors.sentry.sentrymock")

def list_organizations_provider_rejected(value: OrganizationPage, failure: Failure | None = None) -> Case[OrganizationPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_organizations_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def list_organizations_invalid_response(value: OrganizationPage, failure: Failure | None = None) -> Case[OrganizationPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_organizations_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def list_organizations_defect(value: OrganizationPage, failure: Failure | None = None) -> Case[OrganizationPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_organizations_defect, '__module__', "dex_connectors.sentry.sentrymock")

def list_organizations_retry(failure: Failure, after_seconds: float = 0) -> Case[OrganizationPage]:
    return Case.retry(failure, after_seconds)

setattr(list_organizations_retry, '__module__', "dex_connectors.sentry.sentrymock")

def list_organizations_default() -> Case[OrganizationPage]:
    return Case.branch_result(LISTED, OrganizationPage(organizations=(Organization(id='789', slug='acme', name='Acme'),)))

setattr(list_organizations_default, '__module__', "dex_connectors.sentry.sentrymock")

def create_organization_created(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_organization_created, '__module__', "dex_connectors.sentry.sentrymock")

def create_organization_provider_rejected(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_organization_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def create_organization_defect(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_organization_defect, '__module__', "dex_connectors.sentry.sentrymock")

def create_organization_uncertain(value: Organization, failure: Failure) -> Case[Organization]:
    return Case.uncertain(value, failure)

setattr(create_organization_uncertain, '__module__', "dex_connectors.sentry.sentrymock")

def create_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[Organization]:
    return Case.retry(failure, after_seconds)

setattr(create_organization_retry, '__module__', "dex_connectors.sentry.sentrymock")

def create_organization_default() -> Case[Organization]:
    return Case.branch_result(CREATED, Organization(id='789', slug='acme', name='Acme'))

setattr(create_organization_default, '__module__', "dex_connectors.sentry.sentrymock")

def get_organization_found(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_organization_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_organization_not_found(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_organization_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_organization_provider_rejected(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_organization_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def get_organization_invalid_response(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_organization_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def get_organization_defect(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_organization_defect, '__module__', "dex_connectors.sentry.sentrymock")

def get_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[Organization]:
    return Case.retry(failure, after_seconds)

setattr(get_organization_retry, '__module__', "dex_connectors.sentry.sentrymock")

def get_organization_default() -> Case[Organization]:
    return Case.branch_result(FOUND, Organization(id='789', slug='acme', name='Acme'))

setattr(get_organization_default, '__module__', "dex_connectors.sentry.sentrymock")

def update_organization_updated(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_organization_updated, '__module__', "dex_connectors.sentry.sentrymock")

def update_organization_not_found(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_organization_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def update_organization_provider_rejected(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_organization_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def update_organization_invalid_response(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_organization_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def update_organization_defect(value: Organization, failure: Failure | None = None) -> Case[Organization]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_organization_defect, '__module__', "dex_connectors.sentry.sentrymock")

def update_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[Organization]:
    return Case.retry(failure, after_seconds)

setattr(update_organization_retry, '__module__', "dex_connectors.sentry.sentrymock")

def update_organization_default() -> Case[Organization]:
    return Case.branch_result(UPDATED, Organization(id='789', slug='acme', name='Acme'))

setattr(update_organization_default, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_updated(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_issue_updated, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_issue_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_issue_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_issue_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_issue_defect, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(update_issue_retry, '__module__', "dex_connectors.sentry.sentrymock")

def update_issue_default() -> Case[Issue]:
    return Case.branch_result(UPDATED, Issue(id='42', short_id='APP-42', title='Example', status='resolved'))

setattr(update_issue_default, '__module__', "dex_connectors.sentry.sentrymock")

def update_project_updated(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_updated, '__module__', "dex_connectors.sentry.sentrymock")

def update_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def update_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def update_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_project_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def update_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_defect, '__module__', "dex_connectors.sentry.sentrymock")

def update_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(update_project_retry, '__module__', "dex_connectors.sentry.sentrymock")

def update_project_default() -> Case[Project]:
    return Case.branch_result(UPDATED, Project(id='43', slug='app', name='Application'))

setattr(update_project_default, '__module__', "dex_connectors.sentry.sentrymock")

def list_project_events_listed(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_project_events_listed, '__module__', "dex_connectors.sentry.sentrymock")

def list_project_events_provider_rejected(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_project_events_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def list_project_events_invalid_response(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_project_events_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def list_project_events_defect(value: IssueEventPage, failure: Failure | None = None) -> Case[IssueEventPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_project_events_defect, '__module__', "dex_connectors.sentry.sentrymock")

def list_project_events_retry(failure: Failure, after_seconds: float = 0) -> Case[IssueEventPage]:
    return Case.retry(failure, after_seconds)

setattr(list_project_events_retry, '__module__', "dex_connectors.sentry.sentrymock")

def list_project_events_default() -> Case[IssueEventPage]:
    return Case.branch_result(LISTED, IssueEventPage(events=(IssueEvent(id='aabbccddeeff00112233445566778899', title='Example', message='Error'),)))

setattr(list_project_events_default, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_event_found(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_event_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_event_not_found(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_event_not_found, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_event_provider_rejected(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_event_provider_rejected, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_event_invalid_response(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_event_invalid_response, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_event_defect(value: IssueEvent, failure: Failure | None = None) -> Case[IssueEvent]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_event_defect, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_event_retry(failure: Failure, after_seconds: float = 0) -> Case[IssueEvent]:
    return Case.retry(failure, after_seconds)

setattr(get_project_event_retry, '__module__', "dex_connectors.sentry.sentrymock")

def get_project_event_default() -> Case[IssueEvent]:
    return Case.branch_result(FOUND, IssueEvent(id='aabbccddeeff00112233445566778899', title='Example', message='Error'))

setattr(get_project_event_default, '__module__', "dex_connectors.sentry.sentrymock")


class Mock:

    def __init__(self, connection_name: str = "sentry") -> None:
        self.create_team_script: Mutation[CreateTeamInput, Team] = Mutation(CREATE_TEAM_DEFINITION)
        self.create_team_script.default(create_team_default())
        self.get_team_script: Query[GetTeamInput, Team] = Query(GET_TEAM_DEFINITION)
        self.get_team_script.default(get_team_default())
        self.list_teams_script: Query[ListTeamsInput, TeamPage] = Query(LIST_TEAMS_DEFINITION)
        self.list_teams_script.default(list_teams_default())
        self.update_team_script: Mutation[UpdateTeamInput, Team] = Mutation(UPDATE_TEAM_DEFINITION)
        self.update_team_script.default(update_team_default())
        self.delete_team_script: Mutation[DeleteTeamInput, DeletedTeam] = Mutation(DELETE_TEAM_DEFINITION)
        self.delete_team_script.default(delete_team_default())
        self.create_release_script: Mutation[CreateReleaseInput, Release] = Mutation(CREATE_RELEASE_DEFINITION)
        self.create_release_script.default(create_release_default())
        self.get_release_script: Query[GetReleaseInput, Release] = Query(GET_RELEASE_DEFINITION)
        self.get_release_script.default(get_release_default())
        self.list_releases_script: Query[ListReleasesInput, ReleasePage] = Query(LIST_RELEASES_DEFINITION)
        self.list_releases_script.default(list_releases_default())
        self.update_release_script: Mutation[UpdateReleaseInput, Release] = Mutation(UPDATE_RELEASE_DEFINITION)
        self.update_release_script.default(update_release_default())
        self.delete_release_script: Mutation[DeleteReleaseInput, DeletedRelease] = Mutation(DELETE_RELEASE_DEFINITION)
        self.delete_release_script.default(delete_release_default())
        self.create_project_script: Mutation[CreateProjectInput, Project] = Mutation(CREATE_PROJECT_DEFINITION)
        self.create_project_script.default(create_project_default())
        self.assign_issue_script: Mutation[AssignIssueInput, Issue] = Mutation(ASSIGN_ISSUE_DEFINITION)
        self.assign_issue_script.default(assign_issue_default())
        self.delete_issue_script: Mutation[DeleteIssueInput, DeletedIssue] = Mutation(DELETE_ISSUE_DEFINITION)
        self.delete_issue_script.default(delete_issue_default())
        self.rename_project_script: Mutation[RenameProjectInput, Project] = Mutation(RENAME_PROJECT_DEFINITION)
        self.rename_project_script.default(rename_project_default())
        self.delete_project_script: Mutation[DeleteProjectInput, DeletedProject] = Mutation(DELETE_PROJECT_DEFINITION)
        self.delete_project_script.default(delete_project_default())
        self.list_issues_script: Query[ListIssuesInput, IssuePage] = Query(LIST_ISSUES_DEFINITION)
        self.list_issues_script.default(list_issues_default())
        self.get_issue_script: Query[GetIssueInput, Issue] = Query(GET_ISSUE_DEFINITION)
        self.get_issue_script.default(get_issue_default())
        self.update_issue_status_script: Mutation[UpdateIssueStatusInput, Issue] = Mutation(UPDATE_ISSUE_STATUS_DEFINITION)
        self.update_issue_status_script.default(update_issue_status_default())
        self.list_issue_events_script: Query[ListIssueEventsInput, IssueEventPage] = Query(LIST_ISSUE_EVENTS_DEFINITION)
        self.list_issue_events_script.default(list_issue_events_default())
        self.get_issue_event_script: Query[GetIssueEventInput, IssueEvent] = Query(GET_ISSUE_EVENT_DEFINITION)
        self.get_issue_event_script.default(get_issue_event_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_default())
        self.get_project_script: Query[GetProjectInput, Project] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_default())
        self.list_organizations_script: Query[ListOrganizationsInput, OrganizationPage] = Query(LIST_ORGANIZATIONS_DEFINITION)
        self.list_organizations_script.default(list_organizations_default())
        self.create_organization_script: Mutation[CreateOrganizationInput, Organization] = Mutation(CREATE_ORGANIZATION_DEFINITION)
        self.create_organization_script.default(create_organization_default())
        self.get_organization_script: Query[GetOrganizationInput, Organization] = Query(GET_ORGANIZATION_DEFINITION)
        self.get_organization_script.default(get_organization_default())
        self.update_organization_script: Mutation[UpdateOrganizationInput, Organization] = Mutation(UPDATE_ORGANIZATION_DEFINITION)
        self.update_organization_script.default(update_organization_default())
        self.update_issue_script: Mutation[UpdateIssueInput, Issue] = Mutation(UPDATE_ISSUE_DEFINITION)
        self.update_issue_script.default(update_issue_default())
        self.update_project_script: Mutation[UpdateProjectInput, Project] = Mutation(UPDATE_PROJECT_DEFINITION)
        self.update_project_script.default(update_project_default())
        self.list_project_events_script: Query[ListProjectEventsInput, IssueEventPage] = Query(LIST_PROJECT_EVENTS_DEFINITION)
        self.list_project_events_script.default(list_project_events_default())
        self.get_project_event_script: Query[GetProjectEventInput, IssueEvent] = Query(GET_PROJECT_EVENT_DEFINITION)
        self.get_project_event_script.default(get_project_event_default())
        self._connection = new_connection_with_operations(
            create_team=self.create_team_script,
            get_team=self.get_team_script,
            list_teams=self.list_teams_script,
            update_team=self.update_team_script,
            delete_team=self.delete_team_script,
            create_release=self.create_release_script,
            get_release=self.get_release_script,
            list_releases=self.list_releases_script,
            update_release=self.update_release_script,
            delete_release=self.delete_release_script,
            create_project=self.create_project_script,
            assign_issue=self.assign_issue_script,
            delete_issue=self.delete_issue_script,
            rename_project=self.rename_project_script,
            delete_project=self.delete_project_script,
            list_issues=self.list_issues_script,
            get_issue=self.get_issue_script,
            update_issue_status=self.update_issue_status_script,
            list_issue_events=self.list_issue_events_script,
            get_issue_event=self.get_issue_event_script,
            list_projects=self.list_projects_script,
            get_project=self.get_project_script,
            list_organizations=self.list_organizations_script,
            create_organization=self.create_organization_script,
            get_organization=self.get_organization_script,
            update_organization=self.update_organization_script,
            update_issue=self.update_issue_script,
            update_project=self.update_project_script,
            list_project_events=self.list_project_events_script,
            get_project_event=self.get_project_event_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.sentry.sentrymock")

__all__ = [
    "Mock",
    "create_team_created",
    "create_team_provider_rejected",
    "create_team_defect",
    "create_team_uncertain",
    "create_team_retry",
    "create_team_default",
    "get_team_found",
    "get_team_not_found",
    "get_team_provider_rejected",
    "get_team_invalid_response",
    "get_team_defect",
    "get_team_retry",
    "get_team_default",
    "list_teams_listed",
    "list_teams_provider_rejected",
    "list_teams_invalid_response",
    "list_teams_defect",
    "list_teams_retry",
    "list_teams_default",
    "update_team_updated",
    "update_team_not_found",
    "update_team_provider_rejected",
    "update_team_invalid_response",
    "update_team_defect",
    "update_team_retry",
    "update_team_default",
    "delete_team_deleted",
    "delete_team_not_found",
    "delete_team_provider_rejected",
    "delete_team_invalid_response",
    "delete_team_defect",
    "delete_team_retry",
    "delete_team_default",
    "create_release_created",
    "create_release_provider_rejected",
    "create_release_defect",
    "create_release_uncertain",
    "create_release_retry",
    "create_release_default",
    "get_release_found",
    "get_release_not_found",
    "get_release_provider_rejected",
    "get_release_invalid_response",
    "get_release_defect",
    "get_release_retry",
    "get_release_default",
    "list_releases_listed",
    "list_releases_provider_rejected",
    "list_releases_invalid_response",
    "list_releases_defect",
    "list_releases_retry",
    "list_releases_default",
    "update_release_updated",
    "update_release_not_found",
    "update_release_provider_rejected",
    "update_release_invalid_response",
    "update_release_defect",
    "update_release_retry",
    "update_release_default",
    "delete_release_deleted",
    "delete_release_not_found",
    "delete_release_provider_rejected",
    "delete_release_invalid_response",
    "delete_release_defect",
    "delete_release_retry",
    "delete_release_default",
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_defect",
    "create_project_uncertain",
    "create_project_retry",
    "create_project_default",
    "assign_issue_assigned",
    "assign_issue_not_found",
    "assign_issue_provider_rejected",
    "assign_issue_invalid_response",
    "assign_issue_defect",
    "assign_issue_retry",
    "assign_issue_default",
    "delete_issue_deleted",
    "delete_issue_not_found",
    "delete_issue_provider_rejected",
    "delete_issue_invalid_response",
    "delete_issue_defect",
    "delete_issue_retry",
    "delete_issue_default",
    "rename_project_renamed",
    "rename_project_not_found",
    "rename_project_provider_rejected",
    "rename_project_invalid_response",
    "rename_project_defect",
    "rename_project_retry",
    "rename_project_default",
    "delete_project_deleted",
    "delete_project_not_found",
    "delete_project_provider_rejected",
    "delete_project_invalid_response",
    "delete_project_defect",
    "delete_project_retry",
    "delete_project_default",
    "list_issues_listed",
    "list_issues_provider_rejected",
    "list_issues_invalid_response",
    "list_issues_defect",
    "list_issues_retry",
    "list_issues_default",
    "get_issue_found",
    "get_issue_not_found",
    "get_issue_provider_rejected",
    "get_issue_invalid_response",
    "get_issue_defect",
    "get_issue_retry",
    "get_issue_default",
    "update_issue_status_updated",
    "update_issue_status_not_found",
    "update_issue_status_provider_rejected",
    "update_issue_status_invalid_response",
    "update_issue_status_defect",
    "update_issue_status_retry",
    "update_issue_status_default",
    "list_issue_events_listed",
    "list_issue_events_provider_rejected",
    "list_issue_events_invalid_response",
    "list_issue_events_defect",
    "list_issue_events_retry",
    "list_issue_events_default",
    "get_issue_event_found",
    "get_issue_event_not_found",
    "get_issue_event_provider_rejected",
    "get_issue_event_invalid_response",
    "get_issue_event_defect",
    "get_issue_event_retry",
    "get_issue_event_default",
    "list_projects_listed",
    "list_projects_provider_rejected",
    "list_projects_invalid_response",
    "list_projects_defect",
    "list_projects_retry",
    "list_projects_default",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_default",
    "list_organizations_listed",
    "list_organizations_provider_rejected",
    "list_organizations_invalid_response",
    "list_organizations_defect",
    "list_organizations_retry",
    "list_organizations_default",
    "create_organization_created",
    "create_organization_provider_rejected",
    "create_organization_defect",
    "create_organization_uncertain",
    "create_organization_retry",
    "create_organization_default",
    "get_organization_found",
    "get_organization_not_found",
    "get_organization_provider_rejected",
    "get_organization_invalid_response",
    "get_organization_defect",
    "get_organization_retry",
    "get_organization_default",
    "update_organization_updated",
    "update_organization_not_found",
    "update_organization_provider_rejected",
    "update_organization_invalid_response",
    "update_organization_defect",
    "update_organization_retry",
    "update_organization_default",
    "update_issue_updated",
    "update_issue_not_found",
    "update_issue_provider_rejected",
    "update_issue_invalid_response",
    "update_issue_defect",
    "update_issue_retry",
    "update_issue_default",
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_invalid_response",
    "update_project_defect",
    "update_project_retry",
    "update_project_default",
    "list_project_events_listed",
    "list_project_events_provider_rejected",
    "list_project_events_invalid_response",
    "list_project_events_defect",
    "list_project_events_retry",
    "list_project_events_default",
    "get_project_event_found",
    "get_project_event_not_found",
    "get_project_event_provider_rejected",
    "get_project_event_invalid_response",
    "get_project_event_defect",
    "get_project_event_retry",
    "get_project_event_default",
]
