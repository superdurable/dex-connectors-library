# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Typed Vercel deployment pages and deployments."""

from dataclasses import dataclass, field

from ._generated.models import CancelDeploymentInput as CancelDeploymentInput
from ._generated.models import CreateProjectInput as CreateProjectInput
from ._generated.models import DeletedDeployment as DeletedDeployment
from ._generated.models import DeleteDeploymentInput as DeleteDeploymentInput
from ._generated.models import DeletedProject as DeletedProject
from ._generated.models import DeleteProjectInput as DeleteProjectInput
from ._generated.models import Deployment as Deployment
from ._generated.models import GetDeploymentInput as GetDeploymentInput
from ._generated.models import GetProjectInput as GetProjectInput
from ._generated.models import ListDeploymentsInput as ListDeploymentsInput
from ._generated.models import ListProjectDomainsInput as ListProjectDomainsInput
from ._generated.models import ListProjectsInput as ListProjectsInput
from ._generated.models import Project as Project
from ._generated.models import ProjectDomain as ProjectDomain
from ._generated.models import ProjectDomainInput as ProjectDomainInput
from ._generated.models import ProjectDomainsPage as ProjectDomainsPage
from ._generated.models import ProjectDomainsPagePagination as ProjectDomainsPagePagination
from ._generated.models import ProjectsPage as ProjectsPage
from ._generated.models import ProjectsPagePagination as ProjectsPagePagination
from ._generated.models import RemovedProjectDomain as RemovedProjectDomain
from ._generated.models import UpdateProjectDomainInput as UpdateProjectDomainInput
from ._generated.models import UpdateProjectInput as UpdateProjectInput


@dataclass(frozen=True, slots=True)
class Pagination:
    """Vercel's next-page timestamp cursor, or None on the last page."""

    next: int | None = None


@dataclass(frozen=True, slots=True)
class DeploymentsPage:
    """First page of deployments and its pagination cursor."""

    deployments: tuple[Deployment, ...] = ()
    pagination: Pagination = field(default_factory=Pagination)


# connectorctl: model-alias DeploymentsPagePagination=Pagination

ListDeploymentsInput.__doc__ = "Optional team ID; blank lists the personal account's deployments."
Deployment.__doc__ = (
    "Deployment identity, project name, hostname, states, and creation time in Unix milliseconds."
)
GetDeploymentInput.__doc__ = "Deployment ID or hostname, plus the optional owning team ID."
