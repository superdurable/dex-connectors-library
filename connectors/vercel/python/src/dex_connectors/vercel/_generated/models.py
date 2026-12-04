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


# ListDeploymentsInput optionally selects a Vercel team ID.
@dataclass(frozen=True, slots=True)
class ListDeploymentsInput:
    # TeamID is the team ID; blank uses the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(ListDeploymentsInput, '__module__', 'dex_connectors.vercel.models')


# Deployment is a Vercel deployment summary.
@dataclass(frozen=True, slots=True)
class Deployment:
    # UID is the deployment identifier returned by the list endpoint.
    uid: str = ''
    # ID is the identifier returned by some deployment detail responses.
    id: str = ''
    # Name is the Vercel project name.
    name: str = ''
    # URL is the deployment hostname without a scheme.
    url: str = ''
    # State is the list endpoint's deployment state.
    state: str = ''
    # ReadyState is the detail endpoint's deployment state.
    ready_state: str = _dataclass_field(default='', metadata={'dex_json_name': 'readyState'})
    # Created is the creation timestamp in Unix milliseconds.
    created: int = 0


setattr(Deployment, '__module__', 'dex_connectors.vercel.models')


@dataclass(frozen=True, slots=True)
class DeploymentsPagePagination:
    next: int | None = None


setattr(DeploymentsPagePagination, '__module__', 'dex_connectors.vercel.models')


# DeploymentsPage contains Vercel's deployments and pagination cursor.
@dataclass(frozen=True, slots=True)
class DeploymentsPage:
    # Deployments holds the listed deployments.
    deployments: tuple[Deployment, ...] = ()
    # Pagination contains the next cursor when more results exist.
    pagination: DeploymentsPagePagination = _dataclass_field(default_factory=DeploymentsPagePagination)

    def __post_init__(self) -> None:
        object.__setattr__(self, 'deployments', _replace_nil_slices(self.deployments, 1))


DeploymentsPage.__annotations__['deployments'] = tuple[Deployment, ...] | None
DeploymentsPage.__dataclass_fields__['deployments'].type = tuple[Deployment, ...] | None
setattr(DeploymentsPage, '__module__', 'dex_connectors.vercel.models')


# GetDeploymentInput identifies one deployment and an optional team.
@dataclass(frozen=True, slots=True)
class GetDeploymentInput:
    # IDOrURL is a deployment ID or hostname.
    id_or_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'idOrUrl'})
    # TeamID is the team ID; blank uses the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(GetDeploymentInput, '__module__', 'dex_connectors.vercel.models')


# CancelDeploymentInput identifies a deployment and optional owning team.
@dataclass(frozen=True, slots=True)
class CancelDeploymentInput:
    # DeploymentID is the Vercel deployment ID, beginning dpl_.
    deployment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'deploymentId'})
    # TeamID selects a team; blank uses the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(CancelDeploymentInput, '__module__', 'dex_connectors.vercel.models')


# DeleteDeploymentInput identifies a deployment and optional owning team.
@dataclass(frozen=True, slots=True)
class DeleteDeploymentInput:
    # DeploymentID is the Vercel deployment ID, beginning dpl_.
    deployment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'deploymentId'})
    # TeamID selects a team; blank uses the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(DeleteDeploymentInput, '__module__', 'dex_connectors.vercel.models')


# DeletedDeployment identifies the deployment that is now absent.
@dataclass(frozen=True, slots=True)
class DeletedDeployment:
    # DeploymentID is the requested Vercel deployment ID.
    deployment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'deploymentId'})


setattr(DeletedDeployment, '__module__', 'dex_connectors.vercel.models')


# ListProjectsInput selects a personal account or team.
@dataclass(frozen=True, slots=True)
class ListProjectsInput:
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(ListProjectsInput, '__module__', 'dex_connectors.vercel.models')


# Project contains public Vercel project metadata.
@dataclass(frozen=True, slots=True)
class Project:
    # ID is the stable Vercel project identifier.
    id: str = ''
    # Name is the current project name.
    name: str = ''
    # Framework is the configured framework when present.
    framework: str = ''


setattr(Project, '__module__', 'dex_connectors.vercel.models')


@dataclass(frozen=True, slots=True)
class ProjectsPagePagination:
    next: int | None = None


setattr(ProjectsPagePagination, '__module__', 'dex_connectors.vercel.models')


# ProjectsPage contains one Vercel project page and its next cursor.
@dataclass(frozen=True, slots=True)
class ProjectsPage:
    # Projects contains the returned projects.
    projects: tuple[Project, ...] = ()
    # Pagination carries the next cursor when another page exists.
    pagination: ProjectsPagePagination = _dataclass_field(default_factory=ProjectsPagePagination)

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


ProjectsPage.__annotations__['projects'] = tuple[Project, ...] | None
ProjectsPage.__dataclass_fields__['projects'].type = tuple[Project, ...] | None
setattr(ProjectsPage, '__module__', 'dex_connectors.vercel.models')


# GetProjectInput identifies one project and optional team.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # ProjectID is the Vercel project ID or name.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(GetProjectInput, '__module__', 'dex_connectors.vercel.models')


# CreateProjectInput supplies the exact project name and optional team.
@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    # Name is the unique project name to create.
    name: str = ''
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(CreateProjectInput, '__module__', 'dex_connectors.vercel.models')


# UpdateProjectInput replaces one project's name.
@dataclass(frozen=True, slots=True)
class UpdateProjectInput:
    # ProjectID is the project ID or current name.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name is the replacement project name.
    name: str = ''
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(UpdateProjectInput, '__module__', 'dex_connectors.vercel.models')


# DeleteProjectInput identifies one project to remove.
@dataclass(frozen=True, slots=True)
class DeleteProjectInput:
    # ProjectID is the project ID or name to remove.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(DeleteProjectInput, '__module__', 'dex_connectors.vercel.models')


# DeletedProject identifies the project that is now absent.
@dataclass(frozen=True, slots=True)
class DeletedProject:
    # ProjectID identifies the project now absent.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(DeletedProject, '__module__', 'dex_connectors.vercel.models')


# ListProjectDomainsInput identifies a project and optional team.
@dataclass(frozen=True, slots=True)
class ListProjectDomainsInput:
    # ProjectID is the Vercel project ID or name.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(ListProjectDomainsInput, '__module__', 'dex_connectors.vercel.models')


# ProjectDomain is a domain assigned to a Vercel project.
@dataclass(frozen=True, slots=True)
class ProjectDomain:
    # Name is the fully qualified domain name.
    name: str = ''
    # ProjectID identifies the project that owns the assignment.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # GitBranch is the linked branch when present.
    git_branch: str = _dataclass_field(default='', metadata={'dex_json_name': 'gitBranch'})
    # Verified reports whether the DNS challenge has passed.
    verified: bool = False


setattr(ProjectDomain, '__module__', 'dex_connectors.vercel.models')


@dataclass(frozen=True, slots=True)
class ProjectDomainsPagePagination:
    next: int | None = None


setattr(ProjectDomainsPagePagination, '__module__', 'dex_connectors.vercel.models')


# ProjectDomainsPage contains one page of project domain assignments.
@dataclass(frozen=True, slots=True)
class ProjectDomainsPage:
    # Domains contains the assigned domains.
    domains: tuple[ProjectDomain, ...] = ()
    # Pagination carries the next cursor when another page exists.
    pagination: ProjectDomainsPagePagination = _dataclass_field(default_factory=ProjectDomainsPagePagination)

    def __post_init__(self) -> None:
        object.__setattr__(self, 'domains', _replace_nil_slices(self.domains, 1))


ProjectDomainsPage.__annotations__['domains'] = tuple[ProjectDomain, ...] | None
ProjectDomainsPage.__dataclass_fields__['domains'].type = tuple[ProjectDomain, ...] | None
setattr(ProjectDomainsPage, '__module__', 'dex_connectors.vercel.models')


# ProjectDomainInput identifies a project domain and optional team.
@dataclass(frozen=True, slots=True)
class ProjectDomainInput:
    # ProjectID is the Vercel project ID or name.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Domain is the fully qualified domain name.
    domain: str = ''
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(ProjectDomainInput, '__module__', 'dex_connectors.vercel.models')


# UpdateProjectDomainInput assigns a domain to one Git branch.
@dataclass(frozen=True, slots=True)
class UpdateProjectDomainInput:
    # ProjectID is the Vercel project ID or name.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Domain is the fully qualified domain name.
    domain: str = ''
    # GitBranch is the branch to assign.
    git_branch: str = _dataclass_field(default='', metadata={'dex_json_name': 'gitBranch'})
    # TeamID selects a team; blank selects the personal account.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId', 'dex_json_omit_default': True})


setattr(UpdateProjectDomainInput, '__module__', 'dex_connectors.vercel.models')


# RemovedProjectDomain identifies a domain assignment now absent.
@dataclass(frozen=True, slots=True)
class RemovedProjectDomain:
    # ProjectID is the project from which the domain was removed.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name is the domain removed from the project.
    name: str = ''


setattr(RemovedProjectDomain, '__module__', 'dex_connectors.vercel.models')
