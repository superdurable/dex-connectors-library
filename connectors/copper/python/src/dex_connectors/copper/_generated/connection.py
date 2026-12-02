# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_COMPANY_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_PERSON_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_TASK_DEFINITION, DELETE_COMPANY_DEFINITION, DELETE_LEAD_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, DELETE_PERSON_DEFINITION, DELETE_PROJECT_DEFINITION, DELETE_TASK_DEFINITION, GET_COMPANY_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_PERSON_DEFINITION, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, LIST_COMPANIES_DEFINITION, LIST_CUSTOMER_SOURCES_DEFINITION, LIST_LEADS_DEFINITION, LIST_LEAD_STATUSES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_PEOPLE_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, LIST_USERS_DEFINITION, UPDATE_COMPANY_DEFINITION, UPDATE_LEAD_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION, UPDATE_PERSON_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_TASK_DEFINITION
from ..models import CompaniesPage, CompanyMetadata, CreateCompanyInput, CreateLeadInput, CreateOpportunityInput, CreatePersonInput, CreateProjectInput, CreateTaskInput, CustomerSourcesList, DeleteCompanyInput, DeleteCompanyOutput, DeleteLeadInput, DeleteLeadOutput, DeleteOpportunityInput, DeleteOpportunityOutput, DeletePersonInput, DeletePersonOutput, DeleteProjectInput, DeleteProjectOutput, DeleteTaskInput, DeleteTaskOutput, GetCompanyInput, GetLeadInput, GetOpportunityInput, GetPersonInput, GetProjectInput, GetTaskInput, LeadMetadata, LeadStatusesList, LeadsPage, ListCompaniesInput, ListCustomerSourcesInput, ListLeadStatusesInput, ListLeadsInput, ListOpportunitiesInput, ListPeopleInput, ListProjectsInput, ListTasksInput, ListUsersInput, OpportunitiesPage, OpportunityMetadata, PeoplePage, PersonMetadata, ProjectMetadata, ProjectsPage, TaskMetadata, TasksPage, UpdateCompanyInput, UpdateLeadInput, UpdateOpportunityInput, UpdatePersonInput, UpdateProjectInput, UpdateTaskInput, UsersPage

class Connection:

    __slots__ = ('_create_company', '_get_company', '_list_companies', '_update_company', '_delete_company', '_create_person', '_get_person', '_list_people', '_update_person', '_delete_person', '_list_customer_sources', '_list_lead_statuses', '_list_users', '_create_task', '_list_tasks', '_update_task', '_delete_task', '_get_task', '_create_project', '_list_projects', '_update_project', '_delete_project', '_get_project', '_create_opportunity', '_list_opportunities', '_update_opportunity', '_delete_opportunity', '_get_opportunity', '_create_lead', '_list_leads', '_update_lead', '_delete_lead', '_get_lead', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_company: Mutation[CreateCompanyInput, CompanyMetadata],
        get_company: Query[GetCompanyInput, CompanyMetadata],
        list_companies: Query[ListCompaniesInput, CompaniesPage],
        update_company: Mutation[UpdateCompanyInput, CompanyMetadata],
        delete_company: Mutation[DeleteCompanyInput, DeleteCompanyOutput],
        create_person: Mutation[CreatePersonInput, PersonMetadata],
        get_person: Query[GetPersonInput, PersonMetadata],
        list_people: Query[ListPeopleInput, PeoplePage],
        update_person: Mutation[UpdatePersonInput, PersonMetadata],
        delete_person: Mutation[DeletePersonInput, DeletePersonOutput],
        list_customer_sources: Query[ListCustomerSourcesInput, CustomerSourcesList],
        list_lead_statuses: Query[ListLeadStatusesInput, LeadStatusesList],
        list_users: Query[ListUsersInput, UsersPage],
        create_task: Mutation[CreateTaskInput, TaskMetadata],
        list_tasks: Query[ListTasksInput, TasksPage],
        update_task: Mutation[UpdateTaskInput, TaskMetadata],
        delete_task: Mutation[DeleteTaskInput, DeleteTaskOutput],
        get_task: Query[GetTaskInput, TaskMetadata],
        create_project: Mutation[CreateProjectInput, ProjectMetadata],
        list_projects: Query[ListProjectsInput, ProjectsPage],
        update_project: Mutation[UpdateProjectInput, ProjectMetadata],
        delete_project: Mutation[DeleteProjectInput, DeleteProjectOutput],
        get_project: Query[GetProjectInput, ProjectMetadata],
        create_opportunity: Mutation[CreateOpportunityInput, OpportunityMetadata],
        list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
        update_opportunity: Mutation[UpdateOpportunityInput, OpportunityMetadata],
        delete_opportunity: Mutation[DeleteOpportunityInput, DeleteOpportunityOutput],
        get_opportunity: Query[GetOpportunityInput, OpportunityMetadata],
        create_lead: Mutation[CreateLeadInput, LeadMetadata],
        list_leads: Query[ListLeadsInput, LeadsPage],
        update_lead: Mutation[UpdateLeadInput, LeadMetadata],
        delete_lead: Mutation[DeleteLeadInput, DeleteLeadOutput],
        get_lead: Query[GetLeadInput, LeadMetadata],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_company is None or get_company is None or list_companies is None or update_company is None or delete_company is None or create_person is None or get_person is None or list_people is None or update_person is None or delete_person is None or list_customer_sources is None or list_lead_statuses is None or list_users is None or create_task is None or list_tasks is None or update_task is None or delete_task is None or get_task is None or create_project is None or list_projects is None or update_project is None or delete_project is None or get_project is None or create_opportunity is None or list_opportunities is None or update_opportunity is None or delete_opportunity is None or get_opportunity is None or create_lead is None or list_leads is None or update_lead is None or delete_lead is None or get_lead is None:
            raise ValueError("Copper CRM connection provider and operations are required")
        if create_company.definition().operation != CREATE_COMPANY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_company.definition().operation != GET_COMPANY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_companies.definition().operation != LIST_COMPANIES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if update_company.definition().operation != UPDATE_COMPANY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if delete_company.definition().operation != DELETE_COMPANY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if create_person.definition().operation != CREATE_PERSON_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_person.definition().operation != GET_PERSON_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_people.definition().operation != LIST_PEOPLE_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if update_person.definition().operation != UPDATE_PERSON_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if delete_person.definition().operation != DELETE_PERSON_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_customer_sources.definition().operation != LIST_CUSTOMER_SOURCES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_lead_statuses.definition().operation != LIST_LEAD_STATUSES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_users.definition().operation != LIST_USERS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if create_task.definition().operation != CREATE_TASK_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if update_task.definition().operation != UPDATE_TASK_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if delete_task.definition().operation != DELETE_TASK_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if create_project.definition().operation != CREATE_PROJECT_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if update_project.definition().operation != UPDATE_PROJECT_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if delete_project.definition().operation != DELETE_PROJECT_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if create_opportunity.definition().operation != CREATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_opportunities.definition().operation != LIST_OPPORTUNITIES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if update_opportunity.definition().operation != UPDATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if delete_opportunity.definition().operation != DELETE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_opportunity.definition().operation != GET_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if create_lead.definition().operation != CREATE_LEAD_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_leads.definition().operation != LIST_LEADS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if update_lead.definition().operation != UPDATE_LEAD_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if delete_lead.definition().operation != DELETE_LEAD_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_lead.definition().operation != GET_LEAD_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        self.reference = reference
        self._create_company = create_company
        self._get_company = get_company
        self._list_companies = list_companies
        self._update_company = update_company
        self._delete_company = delete_company
        self._create_person = create_person
        self._get_person = get_person
        self._list_people = list_people
        self._update_person = update_person
        self._delete_person = delete_person
        self._list_customer_sources = list_customer_sources
        self._list_lead_statuses = list_lead_statuses
        self._list_users = list_users
        self._create_task = create_task
        self._list_tasks = list_tasks
        self._update_task = update_task
        self._delete_task = delete_task
        self._get_task = get_task
        self._create_project = create_project
        self._list_projects = list_projects
        self._update_project = update_project
        self._delete_project = delete_project
        self._get_project = get_project
        self._create_opportunity = create_opportunity
        self._list_opportunities = list_opportunities
        self._update_opportunity = update_opportunity
        self._delete_opportunity = delete_opportunity
        self._get_opportunity = get_opportunity
        self._create_lead = create_lead
        self._list_leads = list_leads
        self._update_lead = update_lead
        self._delete_lead = delete_lead
        self._get_lead = get_lead
        self._client = client

    def create_company(self) -> Mutation[CreateCompanyInput, CompanyMetadata]:
        return self._create_company

    def get_company(self) -> Query[GetCompanyInput, CompanyMetadata]:
        return self._get_company

    def list_companies(self) -> Query[ListCompaniesInput, CompaniesPage]:
        return self._list_companies

    def update_company(self) -> Mutation[UpdateCompanyInput, CompanyMetadata]:
        return self._update_company

    def delete_company(self) -> Mutation[DeleteCompanyInput, DeleteCompanyOutput]:
        return self._delete_company

    def create_person(self) -> Mutation[CreatePersonInput, PersonMetadata]:
        return self._create_person

    def get_person(self) -> Query[GetPersonInput, PersonMetadata]:
        return self._get_person

    def list_people(self) -> Query[ListPeopleInput, PeoplePage]:
        return self._list_people

    def update_person(self) -> Mutation[UpdatePersonInput, PersonMetadata]:
        return self._update_person

    def delete_person(self) -> Mutation[DeletePersonInput, DeletePersonOutput]:
        return self._delete_person

    def list_customer_sources(self) -> Query[ListCustomerSourcesInput, CustomerSourcesList]:
        return self._list_customer_sources

    def list_lead_statuses(self) -> Query[ListLeadStatusesInput, LeadStatusesList]:
        return self._list_lead_statuses

    def list_users(self) -> Query[ListUsersInput, UsersPage]:
        return self._list_users

    def create_task(self) -> Mutation[CreateTaskInput, TaskMetadata]:
        return self._create_task

    def list_tasks(self) -> Query[ListTasksInput, TasksPage]:
        return self._list_tasks

    def update_task(self) -> Mutation[UpdateTaskInput, TaskMetadata]:
        return self._update_task

    def delete_task(self) -> Mutation[DeleteTaskInput, DeleteTaskOutput]:
        return self._delete_task

    def get_task(self) -> Query[GetTaskInput, TaskMetadata]:
        return self._get_task

    def create_project(self) -> Mutation[CreateProjectInput, ProjectMetadata]:
        return self._create_project

    def list_projects(self) -> Query[ListProjectsInput, ProjectsPage]:
        return self._list_projects

    def update_project(self) -> Mutation[UpdateProjectInput, ProjectMetadata]:
        return self._update_project

    def delete_project(self) -> Mutation[DeleteProjectInput, DeleteProjectOutput]:
        return self._delete_project

    def get_project(self) -> Query[GetProjectInput, ProjectMetadata]:
        return self._get_project

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, OpportunityMetadata]:
        return self._create_opportunity

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunitiesPage]:
        return self._list_opportunities

    def update_opportunity(self) -> Mutation[UpdateOpportunityInput, OpportunityMetadata]:
        return self._update_opportunity

    def delete_opportunity(self) -> Mutation[DeleteOpportunityInput, DeleteOpportunityOutput]:
        return self._delete_opportunity

    def get_opportunity(self) -> Query[GetOpportunityInput, OpportunityMetadata]:
        return self._get_opportunity

    def create_lead(self) -> Mutation[CreateLeadInput, LeadMetadata]:
        return self._create_lead

    def list_leads(self) -> Query[ListLeadsInput, LeadsPage]:
        return self._list_leads

    def update_lead(self) -> Mutation[UpdateLeadInput, LeadMetadata]:
        return self._update_lead

    def delete_lead(self) -> Mutation[DeleteLeadInput, DeleteLeadOutput]:
        return self._delete_lead

    def get_lead(self) -> Query[GetLeadInput, LeadMetadata]:
        return self._get_lead

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "copper.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Copper CRM connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.copper.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Copper CRM client is required")
    return Connection(reference, client.create_company(), client.get_company(), client.list_companies(), client.update_company(), client.delete_company(), client.create_person(), client.get_person(), client.list_people(), client.update_person(), client.delete_person(), client.list_customer_sources(), client.list_lead_statuses(), client.list_users(), client.create_task(), client.list_tasks(), client.update_task(), client.delete_task(), client.get_task(), client.create_project(), client.list_projects(), client.update_project(), client.delete_project(), client.get_project(), client.create_opportunity(), client.list_opportunities(), client.update_opportunity(), client.delete_opportunity(), client.get_opportunity(), client.create_lead(), client.list_leads(), client.update_lead(), client.delete_lead(), client.get_lead(), client)

setattr(new_connection, '__module__', 'dex_connectors.copper.connection')


def new_connection_with_operations(
    create_company: Mutation[CreateCompanyInput, CompanyMetadata],
    get_company: Query[GetCompanyInput, CompanyMetadata],
    list_companies: Query[ListCompaniesInput, CompaniesPage],
    update_company: Mutation[UpdateCompanyInput, CompanyMetadata],
    delete_company: Mutation[DeleteCompanyInput, DeleteCompanyOutput],
    create_person: Mutation[CreatePersonInput, PersonMetadata],
    get_person: Query[GetPersonInput, PersonMetadata],
    list_people: Query[ListPeopleInput, PeoplePage],
    update_person: Mutation[UpdatePersonInput, PersonMetadata],
    delete_person: Mutation[DeletePersonInput, DeletePersonOutput],
    list_customer_sources: Query[ListCustomerSourcesInput, CustomerSourcesList],
    list_lead_statuses: Query[ListLeadStatusesInput, LeadStatusesList],
    list_users: Query[ListUsersInput, UsersPage],
    create_task: Mutation[CreateTaskInput, TaskMetadata],
    list_tasks: Query[ListTasksInput, TasksPage],
    update_task: Mutation[UpdateTaskInput, TaskMetadata],
    delete_task: Mutation[DeleteTaskInput, DeleteTaskOutput],
    get_task: Query[GetTaskInput, TaskMetadata],
    create_project: Mutation[CreateProjectInput, ProjectMetadata],
    list_projects: Query[ListProjectsInput, ProjectsPage],
    update_project: Mutation[UpdateProjectInput, ProjectMetadata],
    delete_project: Mutation[DeleteProjectInput, DeleteProjectOutput],
    get_project: Query[GetProjectInput, ProjectMetadata],
    create_opportunity: Mutation[CreateOpportunityInput, OpportunityMetadata],
    list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
    update_opportunity: Mutation[UpdateOpportunityInput, OpportunityMetadata],
    delete_opportunity: Mutation[DeleteOpportunityInput, DeleteOpportunityOutput],
    get_opportunity: Query[GetOpportunityInput, OpportunityMetadata],
    create_lead: Mutation[CreateLeadInput, LeadMetadata],
    list_leads: Query[ListLeadsInput, LeadsPage],
    update_lead: Mutation[UpdateLeadInput, LeadMetadata],
    delete_lead: Mutation[DeleteLeadInput, DeleteLeadOutput],
    get_lead: Query[GetLeadInput, LeadMetadata],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_company, get_company, list_companies, update_company, delete_company, create_person, get_person, list_people, update_person, delete_person, list_customer_sources, list_lead_statuses, list_users, create_task, list_tasks, update_task, delete_task, get_task, create_project, list_projects, update_project, delete_project, get_project, create_opportunity, list_opportunities, update_opportunity, delete_opportunity, get_opportunity, create_lead, list_leads, update_lead, delete_lead, get_lead)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.copper.connection')


class CredentialMaterialError(ValueError):
    "Stored Copper CRM credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Copper CRM stored credential does not match the connector credential fields")
        if set(material) - set(('api_key', 'user_email')):
            raise CredentialMaterialError("Copper CRM stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Copper CRM credential api_key has an invalid type")
        user_email = material.get("user_email")
        if user_email is not None and not (isinstance(user_email, str)):
            raise CredentialMaterialError("Copper CRM credential user_email has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Copper CRM credential api_key is required")
        if not user_email:
            raise CredentialMaterialError("Copper CRM credential user_email is required")
        return Credentials(SecretString(api_key), SecretString(user_email))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Copper CRM connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Copper CRM project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Copper CRM project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.copper.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Copper CRM configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Copper CRM configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Copper CRM configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Copper CRM configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
