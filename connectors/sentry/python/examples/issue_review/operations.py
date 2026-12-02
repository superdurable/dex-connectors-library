# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Sentry management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.sentry import (
    AssignIssueInput,
    Connection,
    CreateOrganizationInput,
    CreateProjectInput,
    CreateReleaseInput,
    CreateTeamInput,
    DeletedIssue,
    DeletedProject,
    DeletedRelease,
    DeletedTeam,
    DeleteIssueInput,
    DeleteProjectInput,
    DeleteReleaseInput,
    DeleteTeamInput,
    GetIssueEventInput,
    GetOrganizationInput,
    GetProjectEventInput,
    GetProjectInput,
    GetReleaseInput,
    GetTeamInput,
    Issue,
    IssueEvent,
    IssueEventPage,
    ListIssueEventsInput,
    ListOrganizationsInput,
    ListProjectEventsInput,
    ListProjectsInput,
    ListReleasesInput,
    ListTeamsInput,
    Organization,
    OrganizationPage,
    Project,
    ProjectPage,
    Release,
    ReleasePage,
    RenameProjectInput,
    Team,
    TeamPage,
    UpdateIssueInput,
    UpdateOrganizationInput,
    UpdateProjectInput,
    UpdateReleaseInput,
    UpdateTeamInput,
    new_assign_issue_step,
    new_create_organization_step,
    new_create_project_step,
    new_create_release_step,
    new_create_team_step,
    new_delete_issue_step,
    new_delete_project_step,
    new_delete_release_step,
    new_delete_team_step,
    new_get_issue_event_step,
    new_get_organization_step,
    new_get_project_event_step,
    new_get_project_step,
    new_get_release_step,
    new_get_team_step,
    new_list_issue_events_step,
    new_list_organizations_step,
    new_list_project_events_step,
    new_list_projects_step,
    new_list_releases_step,
    new_list_teams_step,
    new_rename_project_step,
    new_update_issue_step,
    new_update_organization_step,
    new_update_project_step,
    new_update_release_step,
    new_update_team_step,
)

CONNECTION_NAME = "sentry"


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _CreateTeamCompleted(dex.Step[MutationResult[Team]]):
    def get_step_type(self) -> str:
        return "SentryCreateTeamCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Team]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTeamFlow(dex.Flow[CreateTeamInput]):
    """Create a named team with an explicit slug in an organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTeamCompleted()
        self._operation = new_create_team_step(
            step_type="SentryCreateTeam",
            step_input_type=CreateTeamInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Create a named team with an explicit slug in an organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryCreateTeamPython"

    def get_steps(self) -> dex.StepList[CreateTeamInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _GetTeamCompleted(dex.Step[QueryResult[Team]]):
    def get_step_type(self) -> str:
        return "SentryGetTeamCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Team]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTeamFlow(dex.Flow[GetTeamInput]):
    """Retrieve a team by organization and slug."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTeamCompleted()
        self._operation = new_get_team_step(
            step_type="SentryGetTeam",
            step_input_type=GetTeamInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Retrieve a team by organization and slug.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryGetTeamPython"

    def get_steps(self) -> dex.StepList[GetTeamInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _ListTeamsCompleted(dex.Step[QueryResult[TeamPage]]):
    def get_step_type(self) -> str:
        return "SentryListTeamsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TeamPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTeamsFlow(dex.Flow[ListTeamsInput]):
    """List an organization's teams with cursor and search query."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTeamsCompleted()
        self._operation = new_list_teams_step(
            step_type="SentryListTeams",
            step_input_type=ListTeamsInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "List an organization's teams with cursor and search query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryListTeamsPython"

    def get_steps(self) -> dex.StepList[ListTeamsInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _UpdateTeamCompleted(dex.Step[MutationResult[Team]]):
    def get_step_type(self) -> str:
        return "SentryUpdateTeamCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Team]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTeamFlow(dex.Flow[UpdateTeamInput]):
    """Replace a team's slug and name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTeamCompleted()
        self._operation = new_update_team_step(
            step_type="SentryUpdateTeam",
            step_input_type=UpdateTeamInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Replace a team's slug and name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryUpdateTeamPython"

    def get_steps(self) -> dex.StepList[UpdateTeamInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _DeleteTeamCompleted(dex.Step[MutationResult[DeletedTeam]]):
    def get_step_type(self) -> str:
        return "SentryDeleteTeamCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedTeam]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTeamFlow(dex.Flow[DeleteTeamInput]):
    """Schedule a team for deletion."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTeamCompleted()
        self._operation = new_delete_team_step(
            step_type="SentryDeleteTeam",
            step_input_type=DeleteTeamInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Schedule a team for deletion.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryDeleteTeamPython"

    def get_steps(self) -> dex.StepList[DeleteTeamInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _CreateReleaseCompleted(dex.Step[MutationResult[Release]]):
    def get_step_type(self) -> str:
        return "SentryCreateReleaseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Release]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateReleaseFlow(dex.Flow[CreateReleaseInput]):
    """Create a versioned release for one organization project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateReleaseCompleted()
        self._operation = new_create_release_step(
            step_type="SentryCreateRelease",
            step_input_type=CreateReleaseInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Create a versioned release for one organization project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryCreateReleasePython"

    def get_steps(self) -> dex.StepList[CreateReleaseInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _GetReleaseCompleted(dex.Step[QueryResult[Release]]):
    def get_step_type(self) -> str:
        return "SentryGetReleaseCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Release]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetReleaseFlow(dex.Flow[GetReleaseInput]):
    """Retrieve one organization release by version."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetReleaseCompleted()
        self._operation = new_get_release_step(
            step_type="SentryGetRelease",
            step_input_type=GetReleaseInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Retrieve one organization release by version.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryGetReleasePython"

    def get_steps(self) -> dex.StepList[GetReleaseInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _ListReleasesCompleted(dex.Step[QueryResult[ReleasePage]]):
    def get_step_type(self) -> str:
        return "SentryListReleasesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ReleasePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListReleasesFlow(dex.Flow[ListReleasesInput]):
    """List one organization’s releases with a cursor and query filter."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListReleasesCompleted()
        self._operation = new_list_releases_step(
            step_type="SentryListReleases",
            step_input_type=ListReleasesInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "List one organization’s releases with a cursor and query filter.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryListReleasesPython"

    def get_steps(self) -> dex.StepList[ListReleasesInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _UpdateReleaseCompleted(dex.Step[MutationResult[Release]]):
    def get_step_type(self) -> str:
        return "SentryUpdateReleaseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Release]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateReleaseFlow(dex.Flow[UpdateReleaseInput]):
    """Replace selected release metadata and status by version."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateReleaseCompleted()
        self._operation = new_update_release_step(
            step_type="SentryUpdateRelease",
            step_input_type=UpdateReleaseInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Replace selected release metadata and status by version.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryUpdateReleasePython"

    def get_steps(self) -> dex.StepList[UpdateReleaseInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _DeleteReleaseCompleted(dex.Step[MutationResult[DeletedRelease]]):
    def get_step_type(self) -> str:
        return "SentryDeleteReleaseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedRelease]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteReleaseFlow(dex.Flow[DeleteReleaseInput]):
    """Permanently delete one release by version."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteReleaseCompleted()
        self._operation = new_delete_release_step(
            step_type="SentryDeleteRelease",
            step_input_type=DeleteReleaseInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Permanently delete one release by version.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryDeleteReleasePython"

    def get_steps(self) -> dex.StepList[DeleteReleaseInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _CreateProjectCompleted(dex.Step[MutationResult[Project]]):
    def get_step_type(self) -> str:
        return "SentryCreateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProjectFlow(dex.Flow[CreateProjectInput]):
    """Create a project under one Sentry team with a stable slug."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProjectCompleted()
        self._operation = new_create_project_step(
            step_type="SentryCreateProject",
            step_input_type=CreateProjectInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Create a project under one Sentry team with a stable slug.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryCreateProjectPython"

    def get_steps(self) -> dex.StepList[CreateProjectInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _AssignIssueCompleted(dex.Step[MutationResult[Issue]]):
    def get_step_type(self) -> str:
        return "SentryAssignIssueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Issue]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AssignIssueFlow(dex.Flow[AssignIssueInput]):
    """Set an issue's assignee to a Sentry user or team."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AssignIssueCompleted()
        self._operation = new_assign_issue_step(
            step_type="SentryAssignIssue",
            step_input_type=AssignIssueInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Set an issue's assignee to a Sentry user or team.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            assigned=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryAssignIssuePython"

    def get_steps(self) -> dex.StepList[AssignIssueInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _DeleteIssueCompleted(dex.Step[MutationResult[DeletedIssue]]):
    def get_step_type(self) -> str:
        return "SentryDeleteIssueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedIssue]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteIssueFlow(dex.Flow[DeleteIssueInput]):
    """Queue a Sentry issue for deletion."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteIssueCompleted()
        self._operation = new_delete_issue_step(
            step_type="SentryDeleteIssue",
            step_input_type=DeleteIssueInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Queue a Sentry issue for deletion.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryDeleteIssuePython"

    def get_steps(self) -> dex.StepList[DeleteIssueInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _RenameProjectCompleted(dex.Step[MutationResult[Project]]):
    def get_step_type(self) -> str:
        return "SentryRenameProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RenameProjectFlow(dex.Flow[RenameProjectInput]):
    """Replace a Sentry project's display name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RenameProjectCompleted()
        self._operation = new_rename_project_step(
            step_type="SentryRenameProject",
            step_input_type=RenameProjectInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Replace a Sentry project's display name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            renamed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryRenameProjectPython"

    def get_steps(self) -> dex.StepList[RenameProjectInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _DeleteProjectCompleted(dex.Step[MutationResult[DeletedProject]]):
    def get_step_type(self) -> str:
        return "SentryDeleteProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedProject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteProjectFlow(dex.Flow[DeleteProjectInput]):
    """Queue a Sentry project for deletion."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteProjectCompleted()
        self._operation = new_delete_project_step(
            step_type="SentryDeleteProject",
            step_input_type=DeleteProjectInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Queue a Sentry project for deletion.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryDeleteProjectPython"

    def get_steps(self) -> dex.StepList[DeleteProjectInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _ListIssueEventsCompleted(dex.Step[QueryResult[IssueEventPage]]):
    def get_step_type(self) -> str:
        return "SentryListIssueEventsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[IssueEventPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListIssueEventsFlow(dex.Flow[ListIssueEventsInput]):
    """List recorded events for one issue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListIssueEventsCompleted()
        self._operation = new_list_issue_events_step(
            step_type="SentryListIssueEvents",
            step_input_type=ListIssueEventsInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "List recorded events for one issue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryListIssueEventsPython"

    def get_steps(self) -> dex.StepList[ListIssueEventsInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _GetIssueEventCompleted(dex.Step[QueryResult[IssueEvent]]):
    def get_step_type(self) -> str:
        return "SentryGetIssueEventCompleted"

    def execute(self, context: dex.Context, input: QueryResult[IssueEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetIssueEventFlow(dex.Flow[GetIssueEventInput]):
    """Retrieve a recorded issue event by ID or latest selector."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetIssueEventCompleted()
        self._operation = new_get_issue_event_step(
            step_type="SentryGetIssueEvent",
            step_input_type=GetIssueEventInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Retrieve a recorded issue event by ID or latest selector.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryGetIssueEventPython"

    def get_steps(self) -> dex.StepList[GetIssueEventInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _ListProjectsCompleted(dex.Step[QueryResult[ProjectPage]]):
    def get_step_type(self) -> str:
        return "SentryListProjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectsFlow(dex.Flow[ListProjectsInput]):
    """List projects in one organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectsCompleted()
        self._operation = new_list_projects_step(
            step_type="SentryListProjects",
            step_input_type=ListProjectsInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "List projects in one organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryListProjectsPython"

    def get_steps(self) -> dex.StepList[ListProjectsInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _GetProjectCompleted(dex.Step[QueryResult[Project]]):
    def get_step_type(self) -> str:
        return "SentryGetProjectCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProjectFlow(dex.Flow[GetProjectInput]):
    """Retrieve one organization project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProjectCompleted()
        self._operation = new_get_project_step(
            step_type="SentryGetProject",
            step_input_type=GetProjectInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Retrieve one organization project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryGetProjectPython"

    def get_steps(self) -> dex.StepList[GetProjectInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _ListOrganizationsCompleted(dex.Step[QueryResult[OrganizationPage]]):
    def get_step_type(self) -> str:
        return "SentryListOrganizationsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrganizationPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrganizationsFlow(dex.Flow[ListOrganizationsInput]):
    """List organizations available to the token."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrganizationsCompleted()
        self._operation = new_list_organizations_step(
            step_type="SentryListOrganizations",
            step_input_type=ListOrganizationsInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "List organizations available to the token.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryListOrganizationsPython"

    def get_steps(self) -> dex.StepList[ListOrganizationsInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _CreateOrganizationCompleted(dex.Step[MutationResult[Organization]]):
    def get_step_type(self) -> str:
        return "SentryCreateOrganizationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Organization]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOrganizationFlow(dex.Flow[CreateOrganizationInput]):
    """Create a Sentry organization for the connected user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOrganizationCompleted()
        self._operation = new_create_organization_step(
            step_type="SentryCreateOrganization",
            step_input_type=CreateOrganizationInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Create a Sentry organization for the connected user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryCreateOrganizationPython"

    def get_steps(self) -> dex.StepList[CreateOrganizationInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _GetOrganizationCompleted(dex.Step[QueryResult[Organization]]):
    def get_step_type(self) -> str:
        return "SentryGetOrganizationCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Organization]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrganizationFlow(dex.Flow[GetOrganizationInput]):
    """Retrieve one organization visible to the token."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrganizationCompleted()
        self._operation = new_get_organization_step(
            step_type="SentryGetOrganization",
            step_input_type=GetOrganizationInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Retrieve one organization visible to the token.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryGetOrganizationPython"

    def get_steps(self) -> dex.StepList[GetOrganizationInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _UpdateOrganizationCompleted(dex.Step[MutationResult[Organization]]):
    def get_step_type(self) -> str:
        return "SentryUpdateOrganizationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Organization]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOrganizationFlow(dex.Flow[UpdateOrganizationInput]):
    """Replace an organization's slug and display name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOrganizationCompleted()
        self._operation = new_update_organization_step(
            step_type="SentryUpdateOrganization",
            step_input_type=UpdateOrganizationInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Replace an organization's slug and display name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryUpdateOrganizationPython"

    def get_steps(self) -> dex.StepList[UpdateOrganizationInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _UpdateIssueCompleted(dex.Step[MutationResult[Issue]]):
    def get_step_type(self) -> str:
        return "SentryUpdateIssueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Issue]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateIssueFlow(dex.Flow[UpdateIssueInput]):
    """Set selected absolute Sentry issue fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateIssueCompleted()
        self._operation = new_update_issue_step(
            step_type="SentryUpdateIssue",
            step_input_type=UpdateIssueInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Set selected absolute Sentry issue fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryUpdateIssuePython"

    def get_steps(self) -> dex.StepList[UpdateIssueInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _UpdateProjectCompleted(dex.Step[MutationResult[Project]]):
    def get_step_type(self) -> str:
        return "SentryUpdateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProjectFlow(dex.Flow[UpdateProjectInput]):
    """Set selected absolute Sentry project fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProjectCompleted()
        self._operation = new_update_project_step(
            step_type="SentryUpdateProject",
            step_input_type=UpdateProjectInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Set selected absolute Sentry project fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryUpdateProjectPython"

    def get_steps(self) -> dex.StepList[UpdateProjectInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _ListProjectEventsCompleted(dex.Step[QueryResult[IssueEventPage]]):
    def get_step_type(self) -> str:
        return "SentryListProjectEventsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[IssueEventPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectEventsFlow(dex.Flow[ListProjectEventsInput]):
    """List one project page of Sentry error events."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectEventsCompleted()
        self._operation = new_list_project_events_step(
            step_type="SentryListProjectEvents",
            step_input_type=ListProjectEventsInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "List one project page of Sentry error events.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryListProjectEventsPython"

    def get_steps(self) -> dex.StepList[ListProjectEventsInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sentry group-label:"Sentry"
# dex:explanation text:"Return the successful result."
class _GetProjectEventCompleted(dex.Step[QueryResult[IssueEvent]]):
    def get_step_type(self) -> str:
        return "SentryGetProjectEventCompleted"

    def execute(self, context: dex.Context, input: QueryResult[IssueEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProjectEventFlow(dex.Flow[GetProjectEventInput]):
    """Retrieve one event by its project and event ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProjectEventCompleted()
        self._operation = new_get_project_event_step(
            step_type="SentryGetProjectEvent",
            step_input_type=GetProjectEventInput,
            annotations={
                "groupId": "sentry",
                "groupLabel": "Sentry",
                "explanation": "Retrieve one event by its project and event ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SentryGetProjectEventPython"

    def get_steps(self) -> dex.StepList[GetProjectEventInput]:
        """Register the Sentry operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
