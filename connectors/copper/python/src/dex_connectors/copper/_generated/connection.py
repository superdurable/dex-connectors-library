# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_COMPANY_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_PERSON_DEFINITION, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, LIST_COMPANIES_DEFINITION, LIST_CUSTOMER_SOURCES_DEFINITION, LIST_LEADS_DEFINITION, LIST_LEAD_STATUSES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_PEOPLE_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, LIST_USERS_DEFINITION
from ..models import CompaniesPage, CompanyMetadata, CustomerSourcesList, GetCompanyInput, GetLeadInput, GetOpportunityInput, GetPersonInput, GetProjectInput, GetTaskInput, LeadMetadata, LeadStatusesList, LeadsPage, ListCompaniesInput, ListCustomerSourcesInput, ListLeadStatusesInput, ListLeadsInput, ListOpportunitiesInput, ListPeopleInput, ListProjectsInput, ListTasksInput, ListUsersInput, OpportunitiesPage, OpportunityMetadata, PeoplePage, PersonMetadata, ProjectMetadata, ProjectsPage, TaskMetadata, TasksPage, UsersPage

class Connection:

    __slots__ = ('_get_company', '_list_companies', '_get_person', '_list_people', '_list_customer_sources', '_list_lead_statuses', '_list_users', '_list_tasks', '_get_task', '_list_projects', '_get_project', '_list_opportunities', '_get_opportunity', '_list_leads', '_get_lead', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_company: Query[GetCompanyInput, CompanyMetadata],
        list_companies: Query[ListCompaniesInput, CompaniesPage],
        get_person: Query[GetPersonInput, PersonMetadata],
        list_people: Query[ListPeopleInput, PeoplePage],
        list_customer_sources: Query[ListCustomerSourcesInput, CustomerSourcesList],
        list_lead_statuses: Query[ListLeadStatusesInput, LeadStatusesList],
        list_users: Query[ListUsersInput, UsersPage],
        list_tasks: Query[ListTasksInput, TasksPage],
        get_task: Query[GetTaskInput, TaskMetadata],
        list_projects: Query[ListProjectsInput, ProjectsPage],
        get_project: Query[GetProjectInput, ProjectMetadata],
        list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
        get_opportunity: Query[GetOpportunityInput, OpportunityMetadata],
        list_leads: Query[ListLeadsInput, LeadsPage],
        get_lead: Query[GetLeadInput, LeadMetadata],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_company is None or list_companies is None or get_person is None or list_people is None or list_customer_sources is None or list_lead_statuses is None or list_users is None or list_tasks is None or get_task is None or list_projects is None or get_project is None or list_opportunities is None or get_opportunity is None or list_leads is None or get_lead is None:
            raise ValueError("Copper CRM connection provider and operations are required")
        if get_company.definition().operation != GET_COMPANY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_companies.definition().operation != LIST_COMPANIES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_person.definition().operation != GET_PERSON_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_people.definition().operation != LIST_PEOPLE_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_customer_sources.definition().operation != LIST_CUSTOMER_SOURCES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_lead_statuses.definition().operation != LIST_LEAD_STATUSES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_users.definition().operation != LIST_USERS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_opportunities.definition().operation != LIST_OPPORTUNITIES_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_opportunity.definition().operation != GET_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if list_leads.definition().operation != LIST_LEADS_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        if get_lead.definition().operation != GET_LEAD_DEFINITION.operation:
            raise ValueError("Copper CRM connection operation identity differs")
        self.reference = reference
        self._get_company = get_company
        self._list_companies = list_companies
        self._get_person = get_person
        self._list_people = list_people
        self._list_customer_sources = list_customer_sources
        self._list_lead_statuses = list_lead_statuses
        self._list_users = list_users
        self._list_tasks = list_tasks
        self._get_task = get_task
        self._list_projects = list_projects
        self._get_project = get_project
        self._list_opportunities = list_opportunities
        self._get_opportunity = get_opportunity
        self._list_leads = list_leads
        self._get_lead = get_lead
        self._client = client

    def get_company(self) -> Query[GetCompanyInput, CompanyMetadata]:
        return self._get_company

    def list_companies(self) -> Query[ListCompaniesInput, CompaniesPage]:
        return self._list_companies

    def get_person(self) -> Query[GetPersonInput, PersonMetadata]:
        return self._get_person

    def list_people(self) -> Query[ListPeopleInput, PeoplePage]:
        return self._list_people

    def list_customer_sources(self) -> Query[ListCustomerSourcesInput, CustomerSourcesList]:
        return self._list_customer_sources

    def list_lead_statuses(self) -> Query[ListLeadStatusesInput, LeadStatusesList]:
        return self._list_lead_statuses

    def list_users(self) -> Query[ListUsersInput, UsersPage]:
        return self._list_users

    def list_tasks(self) -> Query[ListTasksInput, TasksPage]:
        return self._list_tasks

    def get_task(self) -> Query[GetTaskInput, TaskMetadata]:
        return self._get_task

    def list_projects(self) -> Query[ListProjectsInput, ProjectsPage]:
        return self._list_projects

    def get_project(self) -> Query[GetProjectInput, ProjectMetadata]:
        return self._get_project

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunitiesPage]:
        return self._list_opportunities

    def get_opportunity(self) -> Query[GetOpportunityInput, OpportunityMetadata]:
        return self._get_opportunity

    def list_leads(self) -> Query[ListLeadsInput, LeadsPage]:
        return self._list_leads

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
    return Connection(reference, client.get_company(), client.list_companies(), client.get_person(), client.list_people(), client.list_customer_sources(), client.list_lead_statuses(), client.list_users(), client.list_tasks(), client.get_task(), client.list_projects(), client.get_project(), client.list_opportunities(), client.get_opportunity(), client.list_leads(), client.get_lead(), client)

setattr(new_connection, '__module__', 'dex_connectors.copper.connection')


def new_connection_with_operations(
    get_company: Query[GetCompanyInput, CompanyMetadata],
    list_companies: Query[ListCompaniesInput, CompaniesPage],
    get_person: Query[GetPersonInput, PersonMetadata],
    list_people: Query[ListPeopleInput, PeoplePage],
    list_customer_sources: Query[ListCustomerSourcesInput, CustomerSourcesList],
    list_lead_statuses: Query[ListLeadStatusesInput, LeadStatusesList],
    list_users: Query[ListUsersInput, UsersPage],
    list_tasks: Query[ListTasksInput, TasksPage],
    get_task: Query[GetTaskInput, TaskMetadata],
    list_projects: Query[ListProjectsInput, ProjectsPage],
    get_project: Query[GetProjectInput, ProjectMetadata],
    list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
    get_opportunity: Query[GetOpportunityInput, OpportunityMetadata],
    list_leads: Query[ListLeadsInput, LeadsPage],
    get_lead: Query[GetLeadInput, LeadMetadata],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_company, list_companies, get_person, list_people, list_customer_sources, list_lead_statuses, list_users, list_tasks, get_task, list_projects, get_project, list_opportunities, get_opportunity, list_leads, get_lead)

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
