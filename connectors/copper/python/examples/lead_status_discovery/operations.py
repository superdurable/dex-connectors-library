# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Copper metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.copper import (
    CompaniesPage,
    CompanyMetadata,
    Connection,
    CustomerSourcesList,
    GetCompanyInput,
    GetOpportunityInput,
    GetPersonInput,
    GetProjectInput,
    GetTaskInput,
    LeadsPage,
    ListCompaniesInput,
    ListCustomerSourcesInput,
    ListLeadsInput,
    ListOpportunitiesInput,
    ListPeopleInput,
    ListProjectsInput,
    ListTasksInput,
    ListUsersInput,
    OpportunitiesPage,
    OpportunityMetadata,
    PeoplePage,
    PersonMetadata,
    ProjectMetadata,
    ProjectsPage,
    TaskMetadata,
    TasksPage,
    UsersPage,
    new_get_company_step,
    new_get_opportunity_step,
    new_get_person_step,
    new_get_project_step,
    new_get_task_step,
    new_list_companies_step,
    new_list_customer_sources_step,
    new_list_leads_step,
    new_list_opportunities_step,
    new_list_people_step,
    new_list_projects_step,
    new_list_tasks_step,
    new_list_users_step,
)

CONNECTION_NAME = "copper"


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _GetCompanyCompleted(dex.Step[QueryResult[CompanyMetadata]]):
    def get_step_type(self) -> str:
        return "CopperGetCompanyCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CompanyMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCompanyFlow(dex.Flow[GetCompanyInput]):
    """Read Copper company."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCompanyCompleted()
        self._operation = new_get_company_step(
            step_type="CopperGetCompany",
            step_input_type=GetCompanyInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Read Copper company.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperGetCompanyPython"

    def get_steps(self) -> dex.StepList[GetCompanyInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListCompaniesCompleted(dex.Step[QueryResult[CompaniesPage]]):
    def get_step_type(self) -> str:
        return "CopperListCompaniesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CompaniesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCompaniesFlow(dex.Flow[ListCompaniesInput]):
    """List Copper companies."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCompaniesCompleted()
        self._operation = new_list_companies_step(
            step_type="CopperListCompanies",
            step_input_type=ListCompaniesInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper companies.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListCompaniesPython"

    def get_steps(self) -> dex.StepList[ListCompaniesInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _GetPersonCompleted(dex.Step[QueryResult[PersonMetadata]]):
    def get_step_type(self) -> str:
        return "CopperGetPersonCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PersonMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPersonFlow(dex.Flow[GetPersonInput]):
    """Read Copper person."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPersonCompleted()
        self._operation = new_get_person_step(
            step_type="CopperGetPerson",
            step_input_type=GetPersonInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Read Copper person.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperGetPersonPython"

    def get_steps(self) -> dex.StepList[GetPersonInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListPeopleCompleted(dex.Step[QueryResult[PeoplePage]]):
    def get_step_type(self) -> str:
        return "CopperListPeopleCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PeoplePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPeopleFlow(dex.Flow[ListPeopleInput]):
    """List Copper people."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPeopleCompleted()
        self._operation = new_list_people_step(
            step_type="CopperListPeople",
            step_input_type=ListPeopleInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper people.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListPeoplePython"

    def get_steps(self) -> dex.StepList[ListPeopleInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListCustomerSourcesCompleted(dex.Step[QueryResult[CustomerSourcesList]]):
    def get_step_type(self) -> str:
        return "CopperListCustomerSourcesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerSourcesList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomerSourcesFlow(dex.Flow[ListCustomerSourcesInput]):
    """List Copper sources."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomerSourcesCompleted()
        self._operation = new_list_customer_sources_step(
            step_type="CopperListCustomerSources",
            step_input_type=ListCustomerSourcesInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper sources.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListCustomerSourcesPython"

    def get_steps(self) -> dex.StepList[ListCustomerSourcesInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListUsersCompleted(dex.Step[QueryResult[UsersPage]]):
    def get_step_type(self) -> str:
        return "CopperListUsersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UsersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListUsersFlow(dex.Flow[ListUsersInput]):
    """List Copper users."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListUsersCompleted()
        self._operation = new_list_users_step(
            step_type="CopperListUsers",
            step_input_type=ListUsersInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper users.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListUsersPython"

    def get_steps(self) -> dex.StepList[ListUsersInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListTasksCompleted(dex.Step[QueryResult[TasksPage]]):
    def get_step_type(self) -> str:
        return "CopperListTasksCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TasksPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTasksFlow(dex.Flow[ListTasksInput]):
    """List Copper tasks."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTasksCompleted()
        self._operation = new_list_tasks_step(
            step_type="CopperListTasks",
            step_input_type=ListTasksInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper tasks.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListTasksPython"

    def get_steps(self) -> dex.StepList[ListTasksInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _GetTaskCompleted(dex.Step[QueryResult[TaskMetadata]]):
    def get_step_type(self) -> str:
        return "CopperGetTaskCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TaskMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTaskFlow(dex.Flow[GetTaskInput]):
    """Read Copper task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTaskCompleted()
        self._operation = new_get_task_step(
            step_type="CopperGetTask",
            step_input_type=GetTaskInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Read Copper task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperGetTaskPython"

    def get_steps(self) -> dex.StepList[GetTaskInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListProjectsCompleted(dex.Step[QueryResult[ProjectsPage]]):
    def get_step_type(self) -> str:
        return "CopperListProjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectsFlow(dex.Flow[ListProjectsInput]):
    """List Copper projects."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectsCompleted()
        self._operation = new_list_projects_step(
            step_type="CopperListProjects",
            step_input_type=ListProjectsInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper projects.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListProjectsPython"

    def get_steps(self) -> dex.StepList[ListProjectsInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _GetProjectCompleted(dex.Step[QueryResult[ProjectMetadata]]):
    def get_step_type(self) -> str:
        return "CopperGetProjectCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProjectFlow(dex.Flow[GetProjectInput]):
    """Read Copper project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProjectCompleted()
        self._operation = new_get_project_step(
            step_type="CopperGetProject",
            step_input_type=GetProjectInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Read Copper project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperGetProjectPython"

    def get_steps(self) -> dex.StepList[GetProjectInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListOpportunitiesCompleted(dex.Step[QueryResult[OpportunitiesPage]]):
    def get_step_type(self) -> str:
        return "CopperListOpportunitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OpportunitiesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOpportunitiesFlow(dex.Flow[ListOpportunitiesInput]):
    """List Copper opportunities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOpportunitiesCompleted()
        self._operation = new_list_opportunities_step(
            step_type="CopperListOpportunities",
            step_input_type=ListOpportunitiesInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper opportunities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListOpportunitiesPython"

    def get_steps(self) -> dex.StepList[ListOpportunitiesInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _GetOpportunityCompleted(dex.Step[QueryResult[OpportunityMetadata]]):
    def get_step_type(self) -> str:
        return "CopperGetOpportunityCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OpportunityMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOpportunityFlow(dex.Flow[GetOpportunityInput]):
    """Read Copper opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOpportunityCompleted()
        self._operation = new_get_opportunity_step(
            step_type="CopperGetOpportunity",
            step_input_type=GetOpportunityInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Read Copper opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperGetOpportunityPython"

    def get_steps(self) -> dex.StepList[GetOpportunityInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _ListLeadsCompleted(dex.Step[QueryResult[LeadsPage]]):
    def get_step_type(self) -> str:
        return "CopperListLeadsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[LeadsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListLeadsFlow(dex.Flow[ListLeadsInput]):
    """List Copper leads."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListLeadsCompleted()
        self._operation = new_list_leads_step(
            step_type="CopperListLeads",
            step_input_type=ListLeadsInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "List Copper leads.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperListLeadsPython"

    def get_steps(self) -> dex.StepList[ListLeadsInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
