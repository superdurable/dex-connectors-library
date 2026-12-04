# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# CreateTeamInput creates a team with a stable slug.
@dataclass(frozen=True, slots=True)
class CreateTeamInput:
    # Organization is the organization slug.
    organization: str = ''
    # Slug is the new team slug.
    slug: str = ''
    # Name is the new team's display name.
    name: str = ''


setattr(CreateTeamInput, '__module__', 'dex_connectors.sentry.models')


# Team contains selected Sentry team metadata.
@dataclass(frozen=True, slots=True)
class Team:
    # ID is the stable Sentry team ID.
    id: str = ''
    # Slug is the team's organization-local URL identifier.
    slug: str = ''
    # Name is the team's display name.
    name: str = ''


setattr(Team, '__module__', 'dex_connectors.sentry.models')


# GetTeamInput selects one team.
@dataclass(frozen=True, slots=True)
class GetTeamInput:
    # Organization is the organization slug.
    organization: str = ''
    # Slug is the team slug.
    slug: str = ''


setattr(GetTeamInput, '__module__', 'dex_connectors.sentry.models')


# ListTeamsInput selects one team page.
@dataclass(frozen=True, slots=True)
class ListTeamsInput:
    # Organization is the organization slug.
    organization: str = ''
    # Cursor is Sentry's opaque page cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Query filters teams by name or slug.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTeamsInput, '__module__', 'dex_connectors.sentry.models')


# TeamPage contains one provider page of teams.
@dataclass(frozen=True, slots=True)
class TeamPage:
    # Teams contains the returned teams.
    teams: tuple[Team, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'teams', _replace_nil_slices(self.teams, 1))


TeamPage.__annotations__['teams'] = tuple[Team, ...] | None
TeamPage.__dataclass_fields__['teams'].type = tuple[Team, ...] | None
setattr(TeamPage, '__module__', 'dex_connectors.sentry.models')


# UpdateTeamInput replaces a team's slug and name.
@dataclass(frozen=True, slots=True)
class UpdateTeamInput:
    # Organization is the organization slug.
    organization: str = ''
    # Slug is the current team slug.
    slug: str = ''
    # NewSlug is the desired team slug.
    new_slug: str = _dataclass_field(default='', metadata={'dex_json_name': 'newSlug'})
    # Name is the desired display name.
    name: str = ''


setattr(UpdateTeamInput, '__module__', 'dex_connectors.sentry.models')


# DeleteTeamInput selects a team for asynchronous deletion.
@dataclass(frozen=True, slots=True)
class DeleteTeamInput:
    # Organization is the organization slug.
    organization: str = ''
    # Slug is the team slug.
    slug: str = ''


setattr(DeleteTeamInput, '__module__', 'dex_connectors.sentry.models')


# DeletedTeam identifies a team accepted for deletion.
@dataclass(frozen=True, slots=True)
class DeletedTeam:
    # Slug is the team slug.
    slug: str = ''


setattr(DeletedTeam, '__module__', 'dex_connectors.sentry.models')


# CreateReleaseInput creates a version for one project.
@dataclass(frozen=True, slots=True)
class CreateReleaseInput:
    # Organization is the organization slug.
    organization: str = ''
    # Project is the project slug.
    project: str = ''
    # Version is the new release version.
    version: str = ''


setattr(CreateReleaseInput, '__module__', 'dex_connectors.sentry.models')


# ReleaseProject identifies an associated Sentry project.
@dataclass(frozen=True, slots=True)
class ReleaseProject:
    # Slug is the project slug.
    slug: str = ''


setattr(ReleaseProject, '__module__', 'dex_connectors.sentry.models')


# Release contains the version and selected metadata of a Sentry release.
@dataclass(frozen=True, slots=True)
class Release:
    # Version is the release identifier unique in the organization.
    version: str = ''
    # Status is open or archived.
    status: str = ''
    # Ref is the associated commit reference when present.
    ref: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # URL points to the source release when present.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Projects lists projects associated with this version.
    projects: tuple[ReleaseProject, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(Release, '__module__', 'dex_connectors.sentry.models')


# GetReleaseInput selects one release by version.
@dataclass(frozen=True, slots=True)
class GetReleaseInput:
    # Organization is the organization slug.
    organization: str = ''
    # Version is the release version.
    version: str = ''


setattr(GetReleaseInput, '__module__', 'dex_connectors.sentry.models')


# ListReleasesInput selects a release page.
@dataclass(frozen=True, slots=True)
class ListReleasesInput:
    # Organization is the organization slug.
    organization: str = ''
    # Cursor is Sentry's opaque page cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Query filters versions by a case-insensitive substring.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListReleasesInput, '__module__', 'dex_connectors.sentry.models')


# ReleasePage contains one provider page of releases.
@dataclass(frozen=True, slots=True)
class ReleasePage:
    # Releases contains one page of releases.
    releases: tuple[Release, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'releases', _replace_nil_slices(self.releases, 1))


ReleasePage.__annotations__['releases'] = tuple[Release, ...] | None
ReleasePage.__dataclass_fields__['releases'].type = tuple[Release, ...] | None
setattr(ReleasePage, '__module__', 'dex_connectors.sentry.models')


# UpdateReleaseInput sets absolute release metadata by version.
@dataclass(frozen=True, slots=True)
class UpdateReleaseInput:
    # Organization is the organization slug.
    organization: str = ''
    # Version is the release version.
    version: str = ''
    # Status is open or archived.
    status: str = ''
    # Ref sets an optional commit reference when nonempty.
    ref: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # URL sets an optional release URL when nonempty.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(UpdateReleaseInput, '__module__', 'dex_connectors.sentry.models')


# DeleteReleaseInput selects one release for permanent deletion.
@dataclass(frozen=True, slots=True)
class DeleteReleaseInput:
    # Organization is the organization slug.
    organization: str = ''
    # Version is the release version.
    version: str = ''


setattr(DeleteReleaseInput, '__module__', 'dex_connectors.sentry.models')


# DeletedRelease confirms accepted deletion of one version.
@dataclass(frozen=True, slots=True)
class DeletedRelease:
    # Version is the deleted release version.
    version: str = ''


setattr(DeletedRelease, '__module__', 'dex_connectors.sentry.models')


# CreateProjectInput creates a project under a Sentry team.
@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # Team is the owning Sentry team slug.
    team: str = ''
    # Name is the project display name.
    name: str = ''
    # Slug is a stable project slug unique within the organization.
    slug: str = ''


setattr(CreateProjectInput, '__module__', 'dex_connectors.sentry.models')


# Project contains selected Sentry project fields.
@dataclass(frozen=True, slots=True)
class Project:
    # ID is the stable Sentry project ID.
    id: str = ''
    # Slug is the project URL slug.
    slug: str = ''
    # Name is the project display name.
    name: str = ''


setattr(Project, '__module__', 'dex_connectors.sentry.models')


# AssignIssueInput selects one issue and its desired assignee.
@dataclass(frozen=True, slots=True)
class AssignIssueInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # ID is the issue ID.
    id: str = ''
    # AssignedTo is a user ID, user email, or team:<team ID>.
    assigned_to: str = _dataclass_field(default='', metadata={'dex_json_name': 'assignedTo'})


setattr(AssignIssueInput, '__module__', 'dex_connectors.sentry.models')


# Issue contains selected issue metadata.
@dataclass(frozen=True, slots=True)
class Issue:
    # ID is the provider's stable resource identifier.
    id: str = ''
    # ShortID is the human-readable Sentry issue identifier.
    short_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'shortId'})
    # Title is the provider's display title.
    title: str = ''
    # Status is the provider's current status.
    status: str = ''


setattr(Issue, '__module__', 'dex_connectors.sentry.models')


# DeleteIssueInput selects one issue for asynchronous deletion.
@dataclass(frozen=True, slots=True)
class DeleteIssueInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # ID is the issue ID.
    id: str = ''


setattr(DeleteIssueInput, '__module__', 'dex_connectors.sentry.models')


# DeletedIssue records an accepted issue deletion.
@dataclass(frozen=True, slots=True)
class DeletedIssue:
    # ID is the queued issue ID.
    id: str = ''


setattr(DeletedIssue, '__module__', 'dex_connectors.sentry.models')


# RenameProjectInput selects a project and its new display name.
@dataclass(frozen=True, slots=True)
class RenameProjectInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # Slug is the current project slug.
    slug: str = ''
    # Name is the desired display name.
    name: str = ''


setattr(RenameProjectInput, '__module__', 'dex_connectors.sentry.models')


# DeleteProjectInput selects one project for asynchronous deletion.
@dataclass(frozen=True, slots=True)
class DeleteProjectInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # Slug is the project slug.
    slug: str = ''


setattr(DeleteProjectInput, '__module__', 'dex_connectors.sentry.models')


# DeletedProject records an accepted project deletion.
@dataclass(frozen=True, slots=True)
class DeletedProject:
    # Slug is the queued project slug.
    slug: str = ''


setattr(DeletedProject, '__module__', 'dex_connectors.sentry.models')


# ListIssuesInput selects one organization's current issues.
@dataclass(frozen=True, slots=True)
class ListIssuesInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # Query is the provider search expression.
    query: str = ''


setattr(ListIssuesInput, '__module__', 'dex_connectors.sentry.models')


# IssuePage is one organization issue response page.
@dataclass(frozen=True, slots=True)
class IssuePage:
    # Issues contains one Sentry issue response page.
    issues: tuple[Issue, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'issues', _replace_nil_slices(self.issues, 1))


IssuePage.__annotations__['issues'] = tuple[Issue, ...] | None
IssuePage.__dataclass_fields__['issues'].type = tuple[Issue, ...] | None
setattr(IssuePage, '__module__', 'dex_connectors.sentry.models')


# GetIssueInput identifies one issue within an organization.
@dataclass(frozen=True, slots=True)
class GetIssueInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # ID is the provider's stable resource identifier.
    id: str = ''


setattr(GetIssueInput, '__module__', 'dex_connectors.sentry.models')


# UpdateIssueStatusInput sets one issue's absolute status.
@dataclass(frozen=True, slots=True)
class UpdateIssueStatusInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # ID is the provider's stable resource identifier.
    id: str = ''
    # Status is the provider's current status.
    status: str = ''


setattr(UpdateIssueStatusInput, '__module__', 'dex_connectors.sentry.models')


# ListIssueEventsInput selects one issue's events and an optional Sentry cursor.
@dataclass(frozen=True, slots=True)
class ListIssueEventsInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # IssueID is the stable Sentry issue ID.
    issue_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'issueId'})
    # Cursor is the opaque next-page cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListIssueEventsInput, '__module__', 'dex_connectors.sentry.models')


# IssueEvent contains selected Sentry event fields.
@dataclass(frozen=True, slots=True)
class IssueEvent:
    # ID is the stable Sentry event ID.
    id: str = ''
    # Title is the event's display title.
    title: str = ''
    # Message is the event's short message.
    message: str = ''


setattr(IssueEvent, '__module__', 'dex_connectors.sentry.models')


# IssueEventPage contains one Sentry issue event page.
@dataclass(frozen=True, slots=True)
class IssueEventPage:
    # Events contains the returned issue events.
    events: tuple[IssueEvent, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'events', _replace_nil_slices(self.events, 1))


IssueEventPage.__annotations__['events'] = tuple[IssueEvent, ...] | None
IssueEventPage.__dataclass_fields__['events'].type = tuple[IssueEvent, ...] | None
setattr(IssueEventPage, '__module__', 'dex_connectors.sentry.models')


# GetIssueEventInput selects one issue event by ID or latest, oldest, or recommended.
@dataclass(frozen=True, slots=True)
class GetIssueEventInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # IssueID is the stable Sentry issue ID.
    issue_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'issueId'})
    # EventID is the event ID or latest, oldest, or recommended.
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(GetIssueEventInput, '__module__', 'dex_connectors.sentry.models')


# ListProjectsInput selects an organization's projects.
@dataclass(frozen=True, slots=True)
class ListProjectsInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # Cursor is the opaque next-page cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Query filters projects by name or slug; blank lists all accessible projects.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListProjectsInput, '__module__', 'dex_connectors.sentry.models')


# ProjectPage contains one Sentry project page.
@dataclass(frozen=True, slots=True)
class ProjectPage:
    # Projects contains the returned projects.
    projects: tuple[Project, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


ProjectPage.__annotations__['projects'] = tuple[Project, ...] | None
ProjectPage.__dataclass_fields__['projects'].type = tuple[Project, ...] | None
setattr(ProjectPage, '__module__', 'dex_connectors.sentry.models')


# GetProjectInput selects one organization project.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # Organization is the Sentry organization slug.
    organization: str = ''
    # Slug is the project slug.
    slug: str = ''


setattr(GetProjectInput, '__module__', 'dex_connectors.sentry.models')


# ListOrganizationsInput selects organizations visible to the token.
@dataclass(frozen=True, slots=True)
class ListOrganizationsInput:
    # Cursor is the opaque next-page cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListOrganizationsInput, '__module__', 'dex_connectors.sentry.models')


# Organization contains selected Sentry organization fields.
@dataclass(frozen=True, slots=True)
class Organization:
    # ID is the stable Sentry organization ID.
    id: str = ''
    # Slug is the organization URL slug.
    slug: str = ''
    # Name is the organization display name.
    name: str = ''


setattr(Organization, '__module__', 'dex_connectors.sentry.models')


# OrganizationPage contains one Sentry organization page.
@dataclass(frozen=True, slots=True)
class OrganizationPage:
    # Organizations contains the returned organizations.
    organizations: tuple[Organization, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'organizations', _replace_nil_slices(self.organizations, 1))


OrganizationPage.__annotations__['organizations'] = tuple[Organization, ...] | None
OrganizationPage.__dataclass_fields__['organizations'].type = tuple[Organization, ...] | None
setattr(OrganizationPage, '__module__', 'dex_connectors.sentry.models')


# CreateOrganizationInput creates an organization for the authenticated Sentry user.
@dataclass(frozen=True, slots=True)
class CreateOrganizationInput:
    # Slug is the new globally unique organization slug.
    slug: str = ''
    # Name is the organization display name.
    name: str = ''
    # AgreeTerms confirms the user agrees to Sentry's terms and privacy policy.
    agree_terms: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'agreeTerms'})


setattr(CreateOrganizationInput, '__module__', 'dex_connectors.sentry.models')


# GetOrganizationInput selects an organization.
@dataclass(frozen=True, slots=True)
class GetOrganizationInput:
    # Slug is the organization slug.
    slug: str = ''


setattr(GetOrganizationInput, '__module__', 'dex_connectors.sentry.models')


# UpdateOrganizationInput replaces an organization's slug and name.
@dataclass(frozen=True, slots=True)
class UpdateOrganizationInput:
    # Slug is the current organization slug.
    slug: str = ''
    # NewSlug is the desired organization slug.
    new_slug: str = _dataclass_field(default='', metadata={'dex_json_name': 'newSlug'})
    # Name is the desired display name.
    name: str = ''


setattr(UpdateOrganizationInput, '__module__', 'dex_connectors.sentry.models')


# UpdateIssueInput sets selected absolute issue fields; nil fields are omitted.
@dataclass(frozen=True, slots=True)
class UpdateIssueInput:
    # Organization is the organization slug.
    organization: str = ''
    # ID is the issue ID.
    id: str = ''
    # Status is resolved, unresolved, ignored, or resolvedInNextRelease.
    status: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # AssignedTo is the user ID, email, or team identifier.
    assigned_to: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'assignedTo', 'dex_json_omit_default': True})
    # HasSeen records whether the connected user has viewed the issue.
    has_seen: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'hasSeen', 'dex_json_omit_default': True})
    # IsBookmarked sets the connected user's bookmark state.
    is_bookmarked: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isBookmarked', 'dex_json_omit_default': True})
    # IsPublic sets public issue visibility.
    is_public: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isPublic', 'dex_json_omit_default': True})
    # IsSubscribed sets the connected user's subscription state.
    is_subscribed: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isSubscribed', 'dex_json_omit_default': True})


setattr(UpdateIssueInput, '__module__', 'dex_connectors.sentry.models')


# UpdateProjectInput sets selected absolute project fields; nil fields are omitted.
@dataclass(frozen=True, slots=True)
class UpdateProjectInput:
    # Organization is the organization slug.
    organization: str = ''
    # Slug is the current project slug.
    slug: str = ''
    # NewSlug is the desired project slug.
    new_slug: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'newSlug', 'dex_json_omit_default': True})
    # Name is the desired display name.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Team is the desired owning team slug.
    team: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Platform is the Sentry platform identifier.
    platform: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # IsBookmarked sets the connected user's bookmark state.
    is_bookmarked: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isBookmarked', 'dex_json_omit_default': True})
    # DigestsMinDelay is the minimum issue digest delay in seconds.
    digests_min_delay: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'digestsMinDelay', 'dex_json_omit_default': True})
    # DigestsMaxDelay is the maximum issue digest delay in seconds.
    digests_max_delay: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'digestsMaxDelay', 'dex_json_omit_default': True})


setattr(UpdateProjectInput, '__module__', 'dex_connectors.sentry.models')


# ListProjectEventsInput selects one page of project error events.
@dataclass(frozen=True, slots=True)
class ListProjectEventsInput:
    # Organization is the organization slug.
    organization: str = ''
    # Project is the project slug.
    project: str = ''
    # Cursor is the opaque provider pagination cursor.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListProjectEventsInput, '__module__', 'dex_connectors.sentry.models')


# GetProjectEventInput selects one project event by its provider ID.
@dataclass(frozen=True, slots=True)
class GetProjectEventInput:
    # Organization is the organization slug.
    organization: str = ''
    # Project is the project slug.
    project: str = ''
    # EventID is the 32-character hexadecimal event ID.
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(GetProjectEventInput, '__module__', 'dex_connectors.sentry.models')
