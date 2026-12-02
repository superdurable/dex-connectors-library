# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CompaniesPage, CompanyMetadata, CustomerSourceMetadata, CustomerSourcesList, GetCompanyInput, GetLeadInput, GetOpportunityInput, GetPersonInput, GetProjectInput, GetTaskInput, LeadMetadata, LeadStatusMetadata, LeadStatusesList, LeadsPage, ListCompaniesInput, ListCustomerSourcesInput, ListLeadStatusesInput, ListLeadsInput, ListOpportunitiesInput, ListPeopleInput, ListProjectsInput, ListTasksInput, ListUsersInput, OpportunitiesPage, OpportunityMetadata, PeoplePage, PersonMetadata, ProjectMetadata, ProjectsPage, TaskMetadata, TasksPage, UserMetadata, UsersPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_COMPANY_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_PERSON_DEFINITION, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COMPANIES_DEFINITION, LIST_CUSTOMER_SOURCES_DEFINITION, LIST_LEADS_DEFINITION, LIST_LEAD_STATUSES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_PEOPLE_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, LIST_USERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_company_found(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_company_found, '__module__', "dex_connectors.copper.coppermock")

def get_company_not_found(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_company_not_found, '__module__', "dex_connectors.copper.coppermock")

def get_company_provider_rejected(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_company_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def get_company_invalid_response(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_company_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def get_company_defect(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_company_defect, '__module__', "dex_connectors.copper.coppermock")

def get_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_company_retry, '__module__', "dex_connectors.copper.coppermock")

def get_company_found_default() -> Case[CompanyMetadata]:
    return Case.branch_result(FOUND, CompanyMetadata(id=26443553, name='Sample Company', email_domain='example.com'))

setattr(get_company_found_default, '__module__', "dex_connectors.copper.coppermock")

def list_companies_listed(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_companies_listed, '__module__', "dex_connectors.copper.coppermock")

def list_companies_provider_rejected(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_companies_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_companies_invalid_response(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_companies_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_companies_defect(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_companies_defect, '__module__', "dex_connectors.copper.coppermock")

def list_companies_retry(failure: Failure, after_seconds: float = 0) -> Case[CompaniesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_companies_retry, '__module__', "dex_connectors.copper.coppermock")

def list_companies_listed_default() -> Case[CompaniesPage]:
    return Case.branch_result(LISTED, CompaniesPage(companies=(CompanyMetadata(id=26443553, name='Sample Company', email_domain='example.com'),)))

setattr(list_companies_listed_default, '__module__', "dex_connectors.copper.coppermock")

def get_person_found(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_person_found, '__module__', "dex_connectors.copper.coppermock")

def get_person_not_found(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_person_not_found, '__module__', "dex_connectors.copper.coppermock")

def get_person_provider_rejected(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_person_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def get_person_invalid_response(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_person_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def get_person_defect(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_person_defect, '__module__', "dex_connectors.copper.coppermock")

def get_person_retry(failure: Failure, after_seconds: float = 0) -> Case[PersonMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_person_retry, '__module__', "dex_connectors.copper.coppermock")

def get_person_found_default() -> Case[PersonMetadata]:
    return Case.branch_result(FOUND, PersonMetadata(id=26443553, name='Sample Person', email='sample@example.com'))

setattr(get_person_found_default, '__module__', "dex_connectors.copper.coppermock")

def list_people_listed(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_people_listed, '__module__', "dex_connectors.copper.coppermock")

def list_people_provider_rejected(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_people_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_people_invalid_response(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_people_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_people_defect(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_people_defect, '__module__', "dex_connectors.copper.coppermock")

def list_people_retry(failure: Failure, after_seconds: float = 0) -> Case[PeoplePage]:
    return Case.retry(failure, after_seconds)

setattr(list_people_retry, '__module__', "dex_connectors.copper.coppermock")

def list_people_listed_default() -> Case[PeoplePage]:
    return Case.branch_result(LISTED, PeoplePage(people=(PersonMetadata(id=26443553, name='Sample Person', email='sample@example.com'),)))

setattr(list_people_listed_default, '__module__', "dex_connectors.copper.coppermock")

def list_customer_sources_listed(value: CustomerSourcesList, failure: Failure | None = None) -> Case[CustomerSourcesList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_customer_sources_listed, '__module__', "dex_connectors.copper.coppermock")

def list_customer_sources_provider_rejected(value: CustomerSourcesList, failure: Failure | None = None) -> Case[CustomerSourcesList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_customer_sources_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_customer_sources_invalid_response(value: CustomerSourcesList, failure: Failure | None = None) -> Case[CustomerSourcesList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_customer_sources_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_customer_sources_defect(value: CustomerSourcesList, failure: Failure | None = None) -> Case[CustomerSourcesList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_customer_sources_defect, '__module__', "dex_connectors.copper.coppermock")

def list_customer_sources_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerSourcesList]:
    return Case.retry(failure, after_seconds)

setattr(list_customer_sources_retry, '__module__', "dex_connectors.copper.coppermock")

def list_customer_sources_listed_default() -> Case[CustomerSourcesList]:
    return Case.branch_result(LISTED, CustomerSourcesList(sources=(CustomerSourceMetadata(id=331240, name='Email'),)))

setattr(list_customer_sources_listed_default, '__module__', "dex_connectors.copper.coppermock")

def list_lead_statuses_listed(value: LeadStatusesList, failure: Failure | None = None) -> Case[LeadStatusesList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_lead_statuses_listed, '__module__', "dex_connectors.copper.coppermock")

def list_lead_statuses_provider_rejected(value: LeadStatusesList, failure: Failure | None = None) -> Case[LeadStatusesList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_lead_statuses_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_lead_statuses_invalid_response(value: LeadStatusesList, failure: Failure | None = None) -> Case[LeadStatusesList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_lead_statuses_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_lead_statuses_defect(value: LeadStatusesList, failure: Failure | None = None) -> Case[LeadStatusesList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_lead_statuses_defect, '__module__', "dex_connectors.copper.coppermock")

def list_lead_statuses_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadStatusesList]:
    return Case.retry(failure, after_seconds)

setattr(list_lead_statuses_retry, '__module__', "dex_connectors.copper.coppermock")

def list_lead_statuses_listed_default() -> Case[LeadStatusesList]:
    return Case.branch_result(LISTED, LeadStatusesList(statuses=(LeadStatusMetadata(id=208231, name='New'),)))

setattr(list_lead_statuses_listed_default, '__module__', "dex_connectors.copper.coppermock")

def list_users_listed(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_users_listed, '__module__', "dex_connectors.copper.coppermock")

def list_users_provider_rejected(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_users_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_users_invalid_response(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_users_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_users_defect(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_users_defect, '__module__', "dex_connectors.copper.coppermock")

def list_users_retry(failure: Failure, after_seconds: float = 0) -> Case[UsersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_users_retry, '__module__', "dex_connectors.copper.coppermock")

def list_users_listed_default() -> Case[UsersPage]:
    return Case.branch_result(LISTED, UsersPage(users=(UserMetadata(id=137658, name='John Doe', email='johndoe@copper.com'),)))

setattr(list_users_listed_default, '__module__', "dex_connectors.copper.coppermock")

def list_tasks_listed(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tasks_listed, '__module__', "dex_connectors.copper.coppermock")

def list_tasks_provider_rejected(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tasks_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_tasks_invalid_response(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tasks_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_tasks_defect(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tasks_defect, '__module__', "dex_connectors.copper.coppermock")

def list_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[TasksPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tasks_retry, '__module__', "dex_connectors.copper.coppermock")

def list_tasks_listed_default() -> Case[TasksPage]:
    return Case.branch_result(LISTED, TasksPage(tasks=(TaskMetadata(id=3726701, name='Sample Task', status='Open'),)))

setattr(list_tasks_listed_default, '__module__', "dex_connectors.copper.coppermock")

def get_task_found(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_task_found, '__module__', "dex_connectors.copper.coppermock")

def get_task_not_found(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_not_found, '__module__', "dex_connectors.copper.coppermock")

def get_task_provider_rejected(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def get_task_invalid_response(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def get_task_defect(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_defect, '__module__', "dex_connectors.copper.coppermock")

def get_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_task_retry, '__module__', "dex_connectors.copper.coppermock")

def get_task_found_default() -> Case[TaskMetadata]:
    return Case.branch_result(FOUND, TaskMetadata(id=3726701, name='Sample Task', status='Open'))

setattr(get_task_found_default, '__module__', "dex_connectors.copper.coppermock")

def list_projects_listed(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_projects_listed, '__module__', "dex_connectors.copper.coppermock")

def list_projects_provider_rejected(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_projects_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_projects_invalid_response(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_projects_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_projects_defect(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_projects_defect, '__module__', "dex_connectors.copper.coppermock")

def list_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_projects_retry, '__module__', "dex_connectors.copper.coppermock")

def list_projects_listed_default() -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, ProjectsPage(projects=(ProjectMetadata(id=208105, name='Sample Project', status='Open'),)))

setattr(list_projects_listed_default, '__module__', "dex_connectors.copper.coppermock")

def get_project_found(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.copper.coppermock")

def get_project_not_found(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.copper.coppermock")

def get_project_provider_rejected(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def get_project_invalid_response(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def get_project_defect(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.copper.coppermock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.copper.coppermock")

def get_project_found_default() -> Case[ProjectMetadata]:
    return Case.branch_result(FOUND, ProjectMetadata(id=208105, name='Sample Project', status='Open'))

setattr(get_project_found_default, '__module__', "dex_connectors.copper.coppermock")

def list_opportunities_listed(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_opportunities_listed, '__module__', "dex_connectors.copper.coppermock")

def list_opportunities_provider_rejected(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_opportunities_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_opportunities_invalid_response(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_opportunities_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_opportunities_defect(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_opportunities_defect, '__module__', "dex_connectors.copper.coppermock")

def list_opportunities_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunitiesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_opportunities_retry, '__module__', "dex_connectors.copper.coppermock")

def list_opportunities_listed_default() -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, OpportunitiesPage(opportunities=(OpportunityMetadata(id=4956209, name='Sample Opportunity', status='Open'),)))

setattr(list_opportunities_listed_default, '__module__', "dex_connectors.copper.coppermock")

def get_opportunity_found(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_opportunity_found, '__module__', "dex_connectors.copper.coppermock")

def get_opportunity_not_found(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_opportunity_not_found, '__module__', "dex_connectors.copper.coppermock")

def get_opportunity_provider_rejected(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_opportunity_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def get_opportunity_invalid_response(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_opportunity_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def get_opportunity_defect(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_opportunity_defect, '__module__', "dex_connectors.copper.coppermock")

def get_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_opportunity_retry, '__module__', "dex_connectors.copper.coppermock")

def get_opportunity_found_default() -> Case[OpportunityMetadata]:
    return Case.branch_result(FOUND, OpportunityMetadata(id=4956209, name='Sample Opportunity', status='Open'))

setattr(get_opportunity_found_default, '__module__', "dex_connectors.copper.coppermock")

def list_leads_listed(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_leads_listed, '__module__', "dex_connectors.copper.coppermock")

def list_leads_provider_rejected(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_leads_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def list_leads_invalid_response(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_leads_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def list_leads_defect(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_leads_defect, '__module__', "dex_connectors.copper.coppermock")

def list_leads_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_leads_retry, '__module__', "dex_connectors.copper.coppermock")

def list_leads_listed_default() -> Case[LeadsPage]:
    return Case.branch_result(LISTED, LeadsPage(leads=(LeadMetadata(id=8894157, name='Sample Lead', status='New'),)))

setattr(list_leads_listed_default, '__module__', "dex_connectors.copper.coppermock")

def get_lead_found(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_lead_found, '__module__', "dex_connectors.copper.coppermock")

def get_lead_not_found(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_lead_not_found, '__module__', "dex_connectors.copper.coppermock")

def get_lead_provider_rejected(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_lead_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def get_lead_invalid_response(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_lead_invalid_response, '__module__', "dex_connectors.copper.coppermock")

def get_lead_defect(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_lead_defect, '__module__', "dex_connectors.copper.coppermock")

def get_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_lead_retry, '__module__', "dex_connectors.copper.coppermock")

def get_lead_found_default() -> Case[LeadMetadata]:
    return Case.branch_result(FOUND, LeadMetadata(id=8894157, name='Sample Lead', status='New', company_name='Example Company'))

setattr(get_lead_found_default, '__module__', "dex_connectors.copper.coppermock")


class Mock:

    def __init__(self, connection_name: str = "copper") -> None:
        self.get_company_script: Query[GetCompanyInput, CompanyMetadata] = Query(GET_COMPANY_DEFINITION)
        self.get_company_script.default(get_company_found_default())
        self.list_companies_script: Query[ListCompaniesInput, CompaniesPage] = Query(LIST_COMPANIES_DEFINITION)
        self.list_companies_script.default(list_companies_listed_default())
        self.get_person_script: Query[GetPersonInput, PersonMetadata] = Query(GET_PERSON_DEFINITION)
        self.get_person_script.default(get_person_found_default())
        self.list_people_script: Query[ListPeopleInput, PeoplePage] = Query(LIST_PEOPLE_DEFINITION)
        self.list_people_script.default(list_people_listed_default())
        self.list_customer_sources_script: Query[ListCustomerSourcesInput, CustomerSourcesList] = Query(LIST_CUSTOMER_SOURCES_DEFINITION)
        self.list_customer_sources_script.default(list_customer_sources_listed_default())
        self.list_lead_statuses_script: Query[ListLeadStatusesInput, LeadStatusesList] = Query(LIST_LEAD_STATUSES_DEFINITION)
        self.list_lead_statuses_script.default(list_lead_statuses_listed_default())
        self.list_users_script: Query[ListUsersInput, UsersPage] = Query(LIST_USERS_DEFINITION)
        self.list_users_script.default(list_users_listed_default())
        self.list_tasks_script: Query[ListTasksInput, TasksPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_listed_default())
        self.get_task_script: Query[GetTaskInput, TaskMetadata] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_found_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectsPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_listed_default())
        self.get_project_script: Query[GetProjectInput, ProjectMetadata] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.list_opportunities_script: Query[ListOpportunitiesInput, OpportunitiesPage] = Query(LIST_OPPORTUNITIES_DEFINITION)
        self.list_opportunities_script.default(list_opportunities_listed_default())
        self.get_opportunity_script: Query[GetOpportunityInput, OpportunityMetadata] = Query(GET_OPPORTUNITY_DEFINITION)
        self.get_opportunity_script.default(get_opportunity_found_default())
        self.list_leads_script: Query[ListLeadsInput, LeadsPage] = Query(LIST_LEADS_DEFINITION)
        self.list_leads_script.default(list_leads_listed_default())
        self.get_lead_script: Query[GetLeadInput, LeadMetadata] = Query(GET_LEAD_DEFINITION)
        self.get_lead_script.default(get_lead_found_default())
        self._connection = new_connection_with_operations(
            get_company=self.get_company_script,
            list_companies=self.list_companies_script,
            get_person=self.get_person_script,
            list_people=self.list_people_script,
            list_customer_sources=self.list_customer_sources_script,
            list_lead_statuses=self.list_lead_statuses_script,
            list_users=self.list_users_script,
            list_tasks=self.list_tasks_script,
            get_task=self.get_task_script,
            list_projects=self.list_projects_script,
            get_project=self.get_project_script,
            list_opportunities=self.list_opportunities_script,
            get_opportunity=self.get_opportunity_script,
            list_leads=self.list_leads_script,
            get_lead=self.get_lead_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.copper.coppermock")

__all__ = [
    "Mock",
    "get_company_found",
    "get_company_not_found",
    "get_company_provider_rejected",
    "get_company_invalid_response",
    "get_company_defect",
    "get_company_retry",
    "get_company_found_default",
    "list_companies_listed",
    "list_companies_provider_rejected",
    "list_companies_invalid_response",
    "list_companies_defect",
    "list_companies_retry",
    "list_companies_listed_default",
    "get_person_found",
    "get_person_not_found",
    "get_person_provider_rejected",
    "get_person_invalid_response",
    "get_person_defect",
    "get_person_retry",
    "get_person_found_default",
    "list_people_listed",
    "list_people_provider_rejected",
    "list_people_invalid_response",
    "list_people_defect",
    "list_people_retry",
    "list_people_listed_default",
    "list_customer_sources_listed",
    "list_customer_sources_provider_rejected",
    "list_customer_sources_invalid_response",
    "list_customer_sources_defect",
    "list_customer_sources_retry",
    "list_customer_sources_listed_default",
    "list_lead_statuses_listed",
    "list_lead_statuses_provider_rejected",
    "list_lead_statuses_invalid_response",
    "list_lead_statuses_defect",
    "list_lead_statuses_retry",
    "list_lead_statuses_listed_default",
    "list_users_listed",
    "list_users_provider_rejected",
    "list_users_invalid_response",
    "list_users_defect",
    "list_users_retry",
    "list_users_listed_default",
    "list_tasks_listed",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_listed_default",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_found_default",
    "list_projects_listed",
    "list_projects_provider_rejected",
    "list_projects_invalid_response",
    "list_projects_defect",
    "list_projects_retry",
    "list_projects_listed_default",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_found_default",
    "list_opportunities_listed",
    "list_opportunities_provider_rejected",
    "list_opportunities_invalid_response",
    "list_opportunities_defect",
    "list_opportunities_retry",
    "list_opportunities_listed_default",
    "get_opportunity_found",
    "get_opportunity_not_found",
    "get_opportunity_provider_rejected",
    "get_opportunity_invalid_response",
    "get_opportunity_defect",
    "get_opportunity_retry",
    "get_opportunity_found_default",
    "list_leads_listed",
    "list_leads_provider_rejected",
    "list_leads_invalid_response",
    "list_leads_defect",
    "list_leads_retry",
    "list_leads_listed_default",
    "get_lead_found",
    "get_lead_not_found",
    "get_lead_provider_rejected",
    "get_lead_invalid_response",
    "get_lead_defect",
    "get_lead_retry",
    "get_lead_found_default",
]
