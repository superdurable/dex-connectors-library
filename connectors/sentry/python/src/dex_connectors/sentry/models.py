# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import AssignIssueInput as AssignIssueInput
from ._generated.models import CreateOrganizationInput as CreateOrganizationInput
from ._generated.models import CreateProjectInput as CreateProjectInput
from ._generated.models import CreateReleaseInput as CreateReleaseInput
from ._generated.models import CreateTeamInput as CreateTeamInput
from ._generated.models import DeletedIssue as DeletedIssue
from ._generated.models import DeletedProject as DeletedProject
from ._generated.models import DeletedRelease as DeletedRelease
from ._generated.models import DeletedTeam as DeletedTeam
from ._generated.models import DeleteIssueInput as DeleteIssueInput
from ._generated.models import DeleteProjectInput as DeleteProjectInput
from ._generated.models import DeleteReleaseInput as DeleteReleaseInput
from ._generated.models import DeleteTeamInput as DeleteTeamInput
from ._generated.models import GetIssueEventInput as GetIssueEventInput
from ._generated.models import (
    GetIssueInput as GetIssueInput,
)
from ._generated.models import GetOrganizationInput as GetOrganizationInput
from ._generated.models import GetProjectEventInput as GetProjectEventInput
from ._generated.models import GetProjectInput as GetProjectInput
from ._generated.models import GetReleaseInput as GetReleaseInput
from ._generated.models import GetTeamInput as GetTeamInput
from ._generated.models import (
    Issue as Issue,
)
from ._generated.models import IssueEvent as IssueEvent
from ._generated.models import IssueEventPage as IssueEventPage
from ._generated.models import IssuePage as IssuePage
from ._generated.models import ListIssueEventsInput as ListIssueEventsInput
from ._generated.models import (
    ListIssuesInput as ListIssuesInput,
)
from ._generated.models import ListOrganizationsInput as ListOrganizationsInput
from ._generated.models import ListProjectEventsInput as ListProjectEventsInput
from ._generated.models import ListProjectsInput as ListProjectsInput
from ._generated.models import ListReleasesInput as ListReleasesInput
from ._generated.models import ListTeamsInput as ListTeamsInput
from ._generated.models import Organization as Organization
from ._generated.models import OrganizationPage as OrganizationPage
from ._generated.models import Project as Project
from ._generated.models import ProjectPage as ProjectPage
from ._generated.models import Release as Release
from ._generated.models import ReleasePage as ReleasePage
from ._generated.models import ReleaseProject as ReleaseProject
from ._generated.models import RenameProjectInput as RenameProjectInput
from ._generated.models import Team as Team
from ._generated.models import TeamPage as TeamPage
from ._generated.models import UpdateIssueInput as UpdateIssueInput
from ._generated.models import (
    UpdateIssueStatusInput as UpdateIssueStatusInput,
)
from ._generated.models import UpdateOrganizationInput as UpdateOrganizationInput
from ._generated.models import UpdateProjectInput as UpdateProjectInput
from ._generated.models import UpdateReleaseInput as UpdateReleaseInput
from ._generated.models import UpdateTeamInput as UpdateTeamInput

IssuePage.__doc__ = "Issues from Sentry's first result page for the query."

ListIssuesInput.__doc__ = "Organization slug and optional Sentry search query, such as is:unresolved."
GetIssueInput.__doc__ = "Organization slug and numeric issue ID text."
UpdateIssueStatusInput.__doc__ = "Organization slug, issue ID, and status: resolved, unresolved, or ignored."
Issue.__doc__ = "Sentry issue summary; short_id is the project-scoped label such as APP-1."
