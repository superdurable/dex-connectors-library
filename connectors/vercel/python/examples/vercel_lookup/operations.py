# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Vercel resource Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.vercel import (
    CancelDeploymentInput,
    Connection,
    CreateProjectInput,
    DeletedDeployment,
    DeleteDeploymentInput,
    DeletedProject,
    DeleteProjectInput,
    Deployment,
    GetProjectInput,
    ListProjectDomainsInput,
    ListProjectsInput,
    Project,
    ProjectDomain,
    ProjectDomainInput,
    ProjectDomainsPage,
    ProjectsPage,
    RemovedProjectDomain,
    UpdateProjectDomainInput,
    UpdateProjectInput,
    new_add_project_domain_step,
    new_cancel_deployment_step,
    new_create_project_step,
    new_delete_deployment_step,
    new_delete_project_step,
    new_get_project_domain_step,
    new_get_project_step,
    new_list_project_domains_step,
    new_list_projects_step,
    new_remove_project_domain_step,
    new_update_project_domain_step,
    new_update_project_step,
    new_verify_project_domain_step,
)

CONNECTION_NAME = "vercel"


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the canceled result."
class _CancelDeploymentCompleted(dex.Step[MutationResult[Deployment]]):
    def get_step_type(self) -> str:
        return "VercelCancelDeploymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Deployment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelDeploymentFlow(dex.Flow[CancelDeploymentInput]):
    """Cancel one pending deployment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelDeploymentCompleted()
        self._operation = new_cancel_deployment_step(
            step_type="VercelCancelDeployment",
            step_input_type=CancelDeploymentInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Cancel one pending deployment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            canceled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelCancelDeploymentPython"

    def get_steps(self) -> dex.StepList[CancelDeploymentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the deleted result."
class _DeleteDeploymentCompleted(dex.Step[MutationResult[DeletedDeployment]]):
    def get_step_type(self) -> str:
        return "VercelDeleteDeploymentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedDeployment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteDeploymentFlow(dex.Flow[DeleteDeploymentInput]):
    """Delete one deployment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteDeploymentCompleted()
        self._operation = new_delete_deployment_step(
            step_type="VercelDeleteDeployment",
            step_input_type=DeleteDeploymentInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Delete one deployment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelDeleteDeploymentPython"

    def get_steps(self) -> dex.StepList[DeleteDeploymentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the listed result."
class _ListProjectsCompleted(dex.Step[QueryResult[ProjectsPage]]):
    def get_step_type(self) -> str:
        return "VercelListProjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectsFlow(dex.Flow[ListProjectsInput]):
    """Read one page of projects."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectsCompleted()
        self._operation = new_list_projects_step(
            step_type="VercelListProjects",
            step_input_type=ListProjectsInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Read one page of projects.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelListProjectsPython"

    def get_steps(self) -> dex.StepList[ListProjectsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the found result."
class _GetProjectCompleted(dex.Step[QueryResult[Project]]):
    def get_step_type(self) -> str:
        return "VercelGetProjectCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProjectFlow(dex.Flow[GetProjectInput]):
    """Read a project by ID or name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProjectCompleted()
        self._operation = new_get_project_step(
            step_type="VercelGetProject",
            step_input_type=GetProjectInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Read a project by ID or name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelGetProjectPython"

    def get_steps(self) -> dex.StepList[GetProjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the created result."
class _CreateProjectCompleted(dex.Step[MutationResult[Project]]):
    def get_step_type(self) -> str:
        return "VercelCreateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProjectFlow(dex.Flow[CreateProjectInput]):
    """Create one named project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProjectCompleted()
        self._operation = new_create_project_step(
            step_type="VercelCreateProject",
            step_input_type=CreateProjectInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Create one named project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelCreateProjectPython"

    def get_steps(self) -> dex.StepList[CreateProjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the updated result."
class _UpdateProjectCompleted(dex.Step[MutationResult[Project]]):
    def get_step_type(self) -> str:
        return "VercelUpdateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProjectFlow(dex.Flow[UpdateProjectInput]):
    """Replace a project name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProjectCompleted()
        self._operation = new_update_project_step(
            step_type="VercelUpdateProject",
            step_input_type=UpdateProjectInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Replace a project name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelUpdateProjectPython"

    def get_steps(self) -> dex.StepList[UpdateProjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the deleted result."
class _DeleteProjectCompleted(dex.Step[MutationResult[DeletedProject]]):
    def get_step_type(self) -> str:
        return "VercelDeleteProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedProject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteProjectFlow(dex.Flow[DeleteProjectInput]):
    """Delete one project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteProjectCompleted()
        self._operation = new_delete_project_step(
            step_type="VercelDeleteProject",
            step_input_type=DeleteProjectInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Delete one project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelDeleteProjectPython"

    def get_steps(self) -> dex.StepList[DeleteProjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the listed result."
class _ListProjectDomainsCompleted(dex.Step[QueryResult[ProjectDomainsPage]]):
    def get_step_type(self) -> str:
        return "VercelListProjectDomainsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectDomainsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectDomainsFlow(dex.Flow[ListProjectDomainsInput]):
    """Read a page of project domain assignments."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectDomainsCompleted()
        self._operation = new_list_project_domains_step(
            step_type="VercelListProjectDomains",
            step_input_type=ListProjectDomainsInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Read a page of project domain assignments.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelListProjectDomainsPython"

    def get_steps(self) -> dex.StepList[ListProjectDomainsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the found result."
class _GetProjectDomainCompleted(dex.Step[QueryResult[ProjectDomain]]):
    def get_step_type(self) -> str:
        return "VercelGetProjectDomainCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectDomain]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProjectDomainFlow(dex.Flow[ProjectDomainInput]):
    """Read one project's domain assignment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProjectDomainCompleted()
        self._operation = new_get_project_domain_step(
            step_type="VercelGetProjectDomain",
            step_input_type=ProjectDomainInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Read one project's domain assignment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelGetProjectDomainPython"

    def get_steps(self) -> dex.StepList[ProjectDomainInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the added result."
class _AddProjectDomainCompleted(dex.Step[MutationResult[ProjectDomain]]):
    def get_step_type(self) -> str:
        return "VercelAddProjectDomainCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectDomain]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddProjectDomainFlow(dex.Flow[ProjectDomainInput]):
    """Assign a domain to a project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddProjectDomainCompleted()
        self._operation = new_add_project_domain_step(
            step_type="VercelAddProjectDomain",
            step_input_type=ProjectDomainInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Assign a domain to a project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelAddProjectDomainPython"

    def get_steps(self) -> dex.StepList[ProjectDomainInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the updated result."
class _UpdateProjectDomainCompleted(dex.Step[MutationResult[ProjectDomain]]):
    def get_step_type(self) -> str:
        return "VercelUpdateProjectDomainCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectDomain]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProjectDomainFlow(dex.Flow[UpdateProjectDomainInput]):
    """Replace the Git branch assigned to a domain."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProjectDomainCompleted()
        self._operation = new_update_project_domain_step(
            step_type="VercelUpdateProjectDomain",
            step_input_type=UpdateProjectDomainInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Replace the Git branch assigned to a domain.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelUpdateProjectDomainPython"

    def get_steps(self) -> dex.StepList[UpdateProjectDomainInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the removed result."
class _RemoveProjectDomainCompleted(dex.Step[MutationResult[RemovedProjectDomain]]):
    def get_step_type(self) -> str:
        return "VercelRemoveProjectDomainCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RemovedProjectDomain]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveProjectDomainFlow(dex.Flow[ProjectDomainInput]):
    """Remove a domain assignment from a project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveProjectDomainCompleted()
        self._operation = new_remove_project_domain_step(
            step_type="VercelRemoveProjectDomain",
            step_input_type=ProjectDomainInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Remove a domain assignment from a project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelRemoveProjectDomainPython"

    def get_steps(self) -> dex.StepList[ProjectDomainInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:vercel group-label:"Vercel"
# dex:explanation text:"Return the verified result."
class _VerifyProjectDomainCompleted(dex.Step[MutationResult[ProjectDomain]]):
    def get_step_type(self) -> str:
        return "VercelVerifyProjectDomainCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectDomain]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class VerifyProjectDomainFlow(dex.Flow[ProjectDomainInput]):
    """Verify the project domain DNS challenge."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _VerifyProjectDomainCompleted()
        self._operation = new_verify_project_domain_step(
            step_type="VercelVerifyProjectDomain",
            step_input_type=ProjectDomainInput,
            annotations={
                "groupId": "vercel",
                "groupLabel": "Vercel",
                "explanation": "Verify the project domain DNS challenge.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            verified=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "VercelVerifyProjectDomainPython"

    def get_steps(self) -> dex.StepList[ProjectDomainInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
