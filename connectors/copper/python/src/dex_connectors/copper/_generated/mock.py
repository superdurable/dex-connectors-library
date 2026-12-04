# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CompaniesPage, CompanyMetadata, CreateCompanyInput, CreateLeadInput, CreateOpportunityInput, CreatePersonInput, CreateProjectInput, CreateTaskInput, CustomerSourceMetadata, CustomerSourcesList, DeleteCompanyInput, DeleteCompanyOutput, DeleteLeadInput, DeleteLeadOutput, DeleteOpportunityInput, DeleteOpportunityOutput, DeletePersonInput, DeletePersonOutput, DeleteProjectInput, DeleteProjectOutput, DeleteTaskInput, DeleteTaskOutput, GetCompanyInput, GetLeadInput, GetOpportunityInput, GetPersonInput, GetProjectInput, GetTaskInput, LeadMetadata, LeadStatusMetadata, LeadStatusesList, LeadsPage, ListCompaniesInput, ListCustomerSourcesInput, ListLeadStatusesInput, ListLeadsInput, ListOpportunitiesInput, ListPeopleInput, ListProjectsInput, ListTasksInput, ListUsersInput, OpportunitiesPage, OpportunityMetadata, PeoplePage, PersonMetadata, ProjectMetadata, ProjectsPage, TaskMetadata, TasksPage, UpdateCompanyInput, UpdateLeadInput, UpdateOpportunityInput, UpdatePersonInput, UpdateProjectInput, UpdateTaskInput, UserMetadata, UsersPage
from .definitions import CONNECTOR_ID, CREATED, CREATE_COMPANY_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_PERSON_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_TASK_DEFINITION, DEFECT, DELETED, DELETE_COMPANY_DEFINITION, DELETE_LEAD_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, DELETE_PERSON_DEFINITION, DELETE_PROJECT_DEFINITION, DELETE_TASK_DEFINITION, FOUND, GET_COMPANY_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_PERSON_DEFINITION, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COMPANIES_DEFINITION, LIST_CUSTOMER_SOURCES_DEFINITION, LIST_LEADS_DEFINITION, LIST_LEAD_STATUSES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_PEOPLE_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, LIST_USERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_COMPANY_DEFINITION, UPDATE_LEAD_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION, UPDATE_PERSON_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_TASK_DEFINITION

def create_company_created(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_company_created, '__module__', "dex_connectors.copper.coppermock")

def create_company_provider_rejected(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_company_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def create_company_uncertain(value: CompanyMetadata, failure: Failure) -> Case[CompanyMetadata]:
    return Case.uncertain(value, failure)

setattr(create_company_uncertain, '__module__', "dex_connectors.copper.coppermock")

def create_company_defect(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_company_defect, '__module__', "dex_connectors.copper.coppermock")

def create_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_company_retry, '__module__', "dex_connectors.copper.coppermock")

def create_company_created_default() -> Case[CompanyMetadata]:
    return Case.branch_result(CREATED, CompanyMetadata(id=26443553, name='Sample Company', email_domain='example.com'))

setattr(create_company_created_default, '__module__', "dex_connectors.copper.coppermock")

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

def update_company_updated(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_company_updated, '__module__', "dex_connectors.copper.coppermock")

def update_company_not_found(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_company_not_found, '__module__', "dex_connectors.copper.coppermock")

def update_company_provider_rejected(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_company_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def update_company_defect(value: CompanyMetadata, failure: Failure | None = None) -> Case[CompanyMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_company_defect, '__module__', "dex_connectors.copper.coppermock")

def update_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_company_retry, '__module__', "dex_connectors.copper.coppermock")

def update_company_updated_default() -> Case[CompanyMetadata]:
    return Case.branch_result(UPDATED, CompanyMetadata(id=26443553, name='Sample Company', details='Updated'))

setattr(update_company_updated_default, '__module__', "dex_connectors.copper.coppermock")

def delete_company_deleted(value: DeleteCompanyOutput, failure: Failure | None = None) -> Case[DeleteCompanyOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_company_deleted, '__module__', "dex_connectors.copper.coppermock")

def delete_company_not_found(value: DeleteCompanyOutput, failure: Failure | None = None) -> Case[DeleteCompanyOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_company_not_found, '__module__', "dex_connectors.copper.coppermock")

def delete_company_provider_rejected(value: DeleteCompanyOutput, failure: Failure | None = None) -> Case[DeleteCompanyOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_company_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def delete_company_defect(value: DeleteCompanyOutput, failure: Failure | None = None) -> Case[DeleteCompanyOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_company_defect, '__module__', "dex_connectors.copper.coppermock")

def delete_company_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteCompanyOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_company_retry, '__module__', "dex_connectors.copper.coppermock")

def delete_company_deleted_default() -> Case[DeleteCompanyOutput]:
    return Case.branch_result(DELETED, DeleteCompanyOutput(id=26443553, deleted=True))

setattr(delete_company_deleted_default, '__module__', "dex_connectors.copper.coppermock")

def create_person_created(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_person_created, '__module__', "dex_connectors.copper.coppermock")

def create_person_provider_rejected(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_person_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def create_person_uncertain(value: PersonMetadata, failure: Failure) -> Case[PersonMetadata]:
    return Case.uncertain(value, failure)

setattr(create_person_uncertain, '__module__', "dex_connectors.copper.coppermock")

def create_person_defect(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_person_defect, '__module__', "dex_connectors.copper.coppermock")

def create_person_retry(failure: Failure, after_seconds: float = 0) -> Case[PersonMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_person_retry, '__module__', "dex_connectors.copper.coppermock")

def create_person_created_default() -> Case[PersonMetadata]:
    return Case.branch_result(CREATED, PersonMetadata(id=26443553, name='Sample Person', email='sample@example.com'))

setattr(create_person_created_default, '__module__', "dex_connectors.copper.coppermock")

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

def update_person_updated(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_person_updated, '__module__', "dex_connectors.copper.coppermock")

def update_person_not_found(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_person_not_found, '__module__', "dex_connectors.copper.coppermock")

def update_person_provider_rejected(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_person_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def update_person_defect(value: PersonMetadata, failure: Failure | None = None) -> Case[PersonMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_person_defect, '__module__', "dex_connectors.copper.coppermock")

def update_person_retry(failure: Failure, after_seconds: float = 0) -> Case[PersonMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_person_retry, '__module__', "dex_connectors.copper.coppermock")

def update_person_updated_default() -> Case[PersonMetadata]:
    return Case.branch_result(UPDATED, PersonMetadata(id=26443553, name='Sample Person', details='Updated'))

setattr(update_person_updated_default, '__module__', "dex_connectors.copper.coppermock")

def delete_person_deleted(value: DeletePersonOutput, failure: Failure | None = None) -> Case[DeletePersonOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_person_deleted, '__module__', "dex_connectors.copper.coppermock")

def delete_person_not_found(value: DeletePersonOutput, failure: Failure | None = None) -> Case[DeletePersonOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_person_not_found, '__module__', "dex_connectors.copper.coppermock")

def delete_person_provider_rejected(value: DeletePersonOutput, failure: Failure | None = None) -> Case[DeletePersonOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_person_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def delete_person_defect(value: DeletePersonOutput, failure: Failure | None = None) -> Case[DeletePersonOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_person_defect, '__module__', "dex_connectors.copper.coppermock")

def delete_person_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletePersonOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_person_retry, '__module__', "dex_connectors.copper.coppermock")

def delete_person_deleted_default() -> Case[DeletePersonOutput]:
    return Case.branch_result(DELETED, DeletePersonOutput(id=26443553, deleted=True))

setattr(delete_person_deleted_default, '__module__', "dex_connectors.copper.coppermock")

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

def create_task_created(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_task_created, '__module__', "dex_connectors.copper.coppermock")

def create_task_provider_rejected(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_task_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def create_task_uncertain(value: TaskMetadata, failure: Failure) -> Case[TaskMetadata]:
    return Case.uncertain(value, failure)

setattr(create_task_uncertain, '__module__', "dex_connectors.copper.coppermock")

def create_task_defect(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_task_defect, '__module__', "dex_connectors.copper.coppermock")

def create_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_task_retry, '__module__', "dex_connectors.copper.coppermock")

def create_task_created_default() -> Case[TaskMetadata]:
    return Case.branch_result(CREATED, TaskMetadata(id=3726701, name='Sample Task', status='Open'))

setattr(create_task_created_default, '__module__', "dex_connectors.copper.coppermock")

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

def update_task_updated(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_task_updated, '__module__', "dex_connectors.copper.coppermock")

def update_task_not_found(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_task_not_found, '__module__', "dex_connectors.copper.coppermock")

def update_task_provider_rejected(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_task_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def update_task_defect(value: TaskMetadata, failure: Failure | None = None) -> Case[TaskMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_task_defect, '__module__', "dex_connectors.copper.coppermock")

def update_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_task_retry, '__module__', "dex_connectors.copper.coppermock")

def update_task_updated_default() -> Case[TaskMetadata]:
    return Case.branch_result(UPDATED, TaskMetadata(id=3726701, name='Sample Task', status='Open'))

setattr(update_task_updated_default, '__module__', "dex_connectors.copper.coppermock")

def delete_task_deleted(value: DeleteTaskOutput, failure: Failure | None = None) -> Case[DeleteTaskOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_task_deleted, '__module__', "dex_connectors.copper.coppermock")

def delete_task_not_found(value: DeleteTaskOutput, failure: Failure | None = None) -> Case[DeleteTaskOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_task_not_found, '__module__', "dex_connectors.copper.coppermock")

def delete_task_provider_rejected(value: DeleteTaskOutput, failure: Failure | None = None) -> Case[DeleteTaskOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_task_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def delete_task_defect(value: DeleteTaskOutput, failure: Failure | None = None) -> Case[DeleteTaskOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_task_defect, '__module__', "dex_connectors.copper.coppermock")

def delete_task_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteTaskOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_task_retry, '__module__', "dex_connectors.copper.coppermock")

def delete_task_deleted_default() -> Case[DeleteTaskOutput]:
    return Case.branch_result(DELETED, DeleteTaskOutput(id=3726701, deleted=True))

setattr(delete_task_deleted_default, '__module__', "dex_connectors.copper.coppermock")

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

def create_project_created(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_project_created, '__module__', "dex_connectors.copper.coppermock")

def create_project_provider_rejected(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_project_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def create_project_uncertain(value: ProjectMetadata, failure: Failure) -> Case[ProjectMetadata]:
    return Case.uncertain(value, failure)

setattr(create_project_uncertain, '__module__', "dex_connectors.copper.coppermock")

def create_project_defect(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_project_defect, '__module__', "dex_connectors.copper.coppermock")

def create_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_project_retry, '__module__', "dex_connectors.copper.coppermock")

def create_project_created_default() -> Case[ProjectMetadata]:
    return Case.branch_result(CREATED, ProjectMetadata(id=208105, name='Sample Project', status='Open'))

setattr(create_project_created_default, '__module__', "dex_connectors.copper.coppermock")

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

def update_project_updated(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_updated, '__module__', "dex_connectors.copper.coppermock")

def update_project_not_found(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_not_found, '__module__', "dex_connectors.copper.coppermock")

def update_project_provider_rejected(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def update_project_defect(value: ProjectMetadata, failure: Failure | None = None) -> Case[ProjectMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_defect, '__module__', "dex_connectors.copper.coppermock")

def update_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_project_retry, '__module__', "dex_connectors.copper.coppermock")

def update_project_updated_default() -> Case[ProjectMetadata]:
    return Case.branch_result(UPDATED, ProjectMetadata(id=208105, name='Sample Project', status='Open'))

setattr(update_project_updated_default, '__module__', "dex_connectors.copper.coppermock")

def delete_project_deleted(value: DeleteProjectOutput, failure: Failure | None = None) -> Case[DeleteProjectOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_project_deleted, '__module__', "dex_connectors.copper.coppermock")

def delete_project_not_found(value: DeleteProjectOutput, failure: Failure | None = None) -> Case[DeleteProjectOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_project_not_found, '__module__', "dex_connectors.copper.coppermock")

def delete_project_provider_rejected(value: DeleteProjectOutput, failure: Failure | None = None) -> Case[DeleteProjectOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_project_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def delete_project_defect(value: DeleteProjectOutput, failure: Failure | None = None) -> Case[DeleteProjectOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_project_defect, '__module__', "dex_connectors.copper.coppermock")

def delete_project_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteProjectOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_project_retry, '__module__', "dex_connectors.copper.coppermock")

def delete_project_deleted_default() -> Case[DeleteProjectOutput]:
    return Case.branch_result(DELETED, DeleteProjectOutput(id=208105, deleted=True))

setattr(delete_project_deleted_default, '__module__', "dex_connectors.copper.coppermock")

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

def create_opportunity_created(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_opportunity_created, '__module__', "dex_connectors.copper.coppermock")

def create_opportunity_provider_rejected(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_opportunity_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def create_opportunity_uncertain(value: OpportunityMetadata, failure: Failure) -> Case[OpportunityMetadata]:
    return Case.uncertain(value, failure)

setattr(create_opportunity_uncertain, '__module__', "dex_connectors.copper.coppermock")

def create_opportunity_defect(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_opportunity_defect, '__module__', "dex_connectors.copper.coppermock")

def create_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_opportunity_retry, '__module__', "dex_connectors.copper.coppermock")

def create_opportunity_created_default() -> Case[OpportunityMetadata]:
    return Case.branch_result(CREATED, OpportunityMetadata(id=4956209, name='Sample Opportunity', status='Open'))

setattr(create_opportunity_created_default, '__module__', "dex_connectors.copper.coppermock")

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

def update_opportunity_updated(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_opportunity_updated, '__module__', "dex_connectors.copper.coppermock")

def update_opportunity_not_found(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_opportunity_not_found, '__module__', "dex_connectors.copper.coppermock")

def update_opportunity_provider_rejected(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_opportunity_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def update_opportunity_defect(value: OpportunityMetadata, failure: Failure | None = None) -> Case[OpportunityMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_opportunity_defect, '__module__', "dex_connectors.copper.coppermock")

def update_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_opportunity_retry, '__module__', "dex_connectors.copper.coppermock")

def update_opportunity_updated_default() -> Case[OpportunityMetadata]:
    return Case.branch_result(UPDATED, OpportunityMetadata(id=4956209, name='Sample Opportunity', status='Open'))

setattr(update_opportunity_updated_default, '__module__', "dex_connectors.copper.coppermock")

def delete_opportunity_deleted(value: DeleteOpportunityOutput, failure: Failure | None = None) -> Case[DeleteOpportunityOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_opportunity_deleted, '__module__', "dex_connectors.copper.coppermock")

def delete_opportunity_not_found(value: DeleteOpportunityOutput, failure: Failure | None = None) -> Case[DeleteOpportunityOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_opportunity_not_found, '__module__', "dex_connectors.copper.coppermock")

def delete_opportunity_provider_rejected(value: DeleteOpportunityOutput, failure: Failure | None = None) -> Case[DeleteOpportunityOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_opportunity_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def delete_opportunity_defect(value: DeleteOpportunityOutput, failure: Failure | None = None) -> Case[DeleteOpportunityOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_opportunity_defect, '__module__', "dex_connectors.copper.coppermock")

def delete_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteOpportunityOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_opportunity_retry, '__module__', "dex_connectors.copper.coppermock")

def delete_opportunity_deleted_default() -> Case[DeleteOpportunityOutput]:
    return Case.branch_result(DELETED, DeleteOpportunityOutput(id=4956209, deleted=True))

setattr(delete_opportunity_deleted_default, '__module__', "dex_connectors.copper.coppermock")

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

def create_lead_created(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_lead_created, '__module__', "dex_connectors.copper.coppermock")

def create_lead_provider_rejected(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_lead_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def create_lead_uncertain(value: LeadMetadata, failure: Failure) -> Case[LeadMetadata]:
    return Case.uncertain(value, failure)

setattr(create_lead_uncertain, '__module__', "dex_connectors.copper.coppermock")

def create_lead_defect(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_lead_defect, '__module__', "dex_connectors.copper.coppermock")

def create_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_lead_retry, '__module__', "dex_connectors.copper.coppermock")

def create_lead_created_default() -> Case[LeadMetadata]:
    return Case.branch_result(CREATED, LeadMetadata(id=8894157, name='Sample Lead', status='New'))

setattr(create_lead_created_default, '__module__', "dex_connectors.copper.coppermock")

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

def update_lead_updated(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_lead_updated, '__module__', "dex_connectors.copper.coppermock")

def update_lead_not_found(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_lead_not_found, '__module__', "dex_connectors.copper.coppermock")

def update_lead_provider_rejected(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_lead_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def update_lead_defect(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_lead_defect, '__module__', "dex_connectors.copper.coppermock")

def update_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_lead_retry, '__module__', "dex_connectors.copper.coppermock")

def update_lead_updated_default() -> Case[LeadMetadata]:
    return Case.branch_result(UPDATED, LeadMetadata(id=8894157, name='Sample Lead', status='New'))

setattr(update_lead_updated_default, '__module__', "dex_connectors.copper.coppermock")

def delete_lead_deleted(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_lead_deleted, '__module__', "dex_connectors.copper.coppermock")

def delete_lead_not_found(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_lead_not_found, '__module__', "dex_connectors.copper.coppermock")

def delete_lead_provider_rejected(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_lead_provider_rejected, '__module__', "dex_connectors.copper.coppermock")

def delete_lead_defect(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_lead_defect, '__module__', "dex_connectors.copper.coppermock")

def delete_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteLeadOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_lead_retry, '__module__', "dex_connectors.copper.coppermock")

def delete_lead_deleted_default() -> Case[DeleteLeadOutput]:
    return Case.branch_result(DELETED, DeleteLeadOutput(id=8894157, deleted=True))

setattr(delete_lead_deleted_default, '__module__', "dex_connectors.copper.coppermock")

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
        self.create_company_script: Mutation[CreateCompanyInput, CompanyMetadata] = Mutation(CREATE_COMPANY_DEFINITION)
        self.create_company_script.default(create_company_created_default())
        self.get_company_script: Query[GetCompanyInput, CompanyMetadata] = Query(GET_COMPANY_DEFINITION)
        self.get_company_script.default(get_company_found_default())
        self.list_companies_script: Query[ListCompaniesInput, CompaniesPage] = Query(LIST_COMPANIES_DEFINITION)
        self.list_companies_script.default(list_companies_listed_default())
        self.update_company_script: Mutation[UpdateCompanyInput, CompanyMetadata] = Mutation(UPDATE_COMPANY_DEFINITION)
        self.update_company_script.default(update_company_updated_default())
        self.delete_company_script: Mutation[DeleteCompanyInput, DeleteCompanyOutput] = Mutation(DELETE_COMPANY_DEFINITION)
        self.delete_company_script.default(delete_company_deleted_default())
        self.create_person_script: Mutation[CreatePersonInput, PersonMetadata] = Mutation(CREATE_PERSON_DEFINITION)
        self.create_person_script.default(create_person_created_default())
        self.get_person_script: Query[GetPersonInput, PersonMetadata] = Query(GET_PERSON_DEFINITION)
        self.get_person_script.default(get_person_found_default())
        self.list_people_script: Query[ListPeopleInput, PeoplePage] = Query(LIST_PEOPLE_DEFINITION)
        self.list_people_script.default(list_people_listed_default())
        self.update_person_script: Mutation[UpdatePersonInput, PersonMetadata] = Mutation(UPDATE_PERSON_DEFINITION)
        self.update_person_script.default(update_person_updated_default())
        self.delete_person_script: Mutation[DeletePersonInput, DeletePersonOutput] = Mutation(DELETE_PERSON_DEFINITION)
        self.delete_person_script.default(delete_person_deleted_default())
        self.list_customer_sources_script: Query[ListCustomerSourcesInput, CustomerSourcesList] = Query(LIST_CUSTOMER_SOURCES_DEFINITION)
        self.list_customer_sources_script.default(list_customer_sources_listed_default())
        self.list_lead_statuses_script: Query[ListLeadStatusesInput, LeadStatusesList] = Query(LIST_LEAD_STATUSES_DEFINITION)
        self.list_lead_statuses_script.default(list_lead_statuses_listed_default())
        self.list_users_script: Query[ListUsersInput, UsersPage] = Query(LIST_USERS_DEFINITION)
        self.list_users_script.default(list_users_listed_default())
        self.create_task_script: Mutation[CreateTaskInput, TaskMetadata] = Mutation(CREATE_TASK_DEFINITION)
        self.create_task_script.default(create_task_created_default())
        self.list_tasks_script: Query[ListTasksInput, TasksPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_listed_default())
        self.update_task_script: Mutation[UpdateTaskInput, TaskMetadata] = Mutation(UPDATE_TASK_DEFINITION)
        self.update_task_script.default(update_task_updated_default())
        self.delete_task_script: Mutation[DeleteTaskInput, DeleteTaskOutput] = Mutation(DELETE_TASK_DEFINITION)
        self.delete_task_script.default(delete_task_deleted_default())
        self.get_task_script: Query[GetTaskInput, TaskMetadata] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_found_default())
        self.create_project_script: Mutation[CreateProjectInput, ProjectMetadata] = Mutation(CREATE_PROJECT_DEFINITION)
        self.create_project_script.default(create_project_created_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectsPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_listed_default())
        self.update_project_script: Mutation[UpdateProjectInput, ProjectMetadata] = Mutation(UPDATE_PROJECT_DEFINITION)
        self.update_project_script.default(update_project_updated_default())
        self.delete_project_script: Mutation[DeleteProjectInput, DeleteProjectOutput] = Mutation(DELETE_PROJECT_DEFINITION)
        self.delete_project_script.default(delete_project_deleted_default())
        self.get_project_script: Query[GetProjectInput, ProjectMetadata] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.create_opportunity_script: Mutation[CreateOpportunityInput, OpportunityMetadata] = Mutation(CREATE_OPPORTUNITY_DEFINITION)
        self.create_opportunity_script.default(create_opportunity_created_default())
        self.list_opportunities_script: Query[ListOpportunitiesInput, OpportunitiesPage] = Query(LIST_OPPORTUNITIES_DEFINITION)
        self.list_opportunities_script.default(list_opportunities_listed_default())
        self.update_opportunity_script: Mutation[UpdateOpportunityInput, OpportunityMetadata] = Mutation(UPDATE_OPPORTUNITY_DEFINITION)
        self.update_opportunity_script.default(update_opportunity_updated_default())
        self.delete_opportunity_script: Mutation[DeleteOpportunityInput, DeleteOpportunityOutput] = Mutation(DELETE_OPPORTUNITY_DEFINITION)
        self.delete_opportunity_script.default(delete_opportunity_deleted_default())
        self.get_opportunity_script: Query[GetOpportunityInput, OpportunityMetadata] = Query(GET_OPPORTUNITY_DEFINITION)
        self.get_opportunity_script.default(get_opportunity_found_default())
        self.create_lead_script: Mutation[CreateLeadInput, LeadMetadata] = Mutation(CREATE_LEAD_DEFINITION)
        self.create_lead_script.default(create_lead_created_default())
        self.list_leads_script: Query[ListLeadsInput, LeadsPage] = Query(LIST_LEADS_DEFINITION)
        self.list_leads_script.default(list_leads_listed_default())
        self.update_lead_script: Mutation[UpdateLeadInput, LeadMetadata] = Mutation(UPDATE_LEAD_DEFINITION)
        self.update_lead_script.default(update_lead_updated_default())
        self.delete_lead_script: Mutation[DeleteLeadInput, DeleteLeadOutput] = Mutation(DELETE_LEAD_DEFINITION)
        self.delete_lead_script.default(delete_lead_deleted_default())
        self.get_lead_script: Query[GetLeadInput, LeadMetadata] = Query(GET_LEAD_DEFINITION)
        self.get_lead_script.default(get_lead_found_default())
        self._connection = new_connection_with_operations(
            create_company=self.create_company_script,
            get_company=self.get_company_script,
            list_companies=self.list_companies_script,
            update_company=self.update_company_script,
            delete_company=self.delete_company_script,
            create_person=self.create_person_script,
            get_person=self.get_person_script,
            list_people=self.list_people_script,
            update_person=self.update_person_script,
            delete_person=self.delete_person_script,
            list_customer_sources=self.list_customer_sources_script,
            list_lead_statuses=self.list_lead_statuses_script,
            list_users=self.list_users_script,
            create_task=self.create_task_script,
            list_tasks=self.list_tasks_script,
            update_task=self.update_task_script,
            delete_task=self.delete_task_script,
            get_task=self.get_task_script,
            create_project=self.create_project_script,
            list_projects=self.list_projects_script,
            update_project=self.update_project_script,
            delete_project=self.delete_project_script,
            get_project=self.get_project_script,
            create_opportunity=self.create_opportunity_script,
            list_opportunities=self.list_opportunities_script,
            update_opportunity=self.update_opportunity_script,
            delete_opportunity=self.delete_opportunity_script,
            get_opportunity=self.get_opportunity_script,
            create_lead=self.create_lead_script,
            list_leads=self.list_leads_script,
            update_lead=self.update_lead_script,
            delete_lead=self.delete_lead_script,
            get_lead=self.get_lead_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.copper.coppermock")

__all__ = [
    "Mock",
    "create_company_created",
    "create_company_provider_rejected",
    "create_company_uncertain",
    "create_company_defect",
    "create_company_retry",
    "create_company_created_default",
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
    "update_company_updated",
    "update_company_not_found",
    "update_company_provider_rejected",
    "update_company_defect",
    "update_company_retry",
    "update_company_updated_default",
    "delete_company_deleted",
    "delete_company_not_found",
    "delete_company_provider_rejected",
    "delete_company_defect",
    "delete_company_retry",
    "delete_company_deleted_default",
    "create_person_created",
    "create_person_provider_rejected",
    "create_person_uncertain",
    "create_person_defect",
    "create_person_retry",
    "create_person_created_default",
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
    "update_person_updated",
    "update_person_not_found",
    "update_person_provider_rejected",
    "update_person_defect",
    "update_person_retry",
    "update_person_updated_default",
    "delete_person_deleted",
    "delete_person_not_found",
    "delete_person_provider_rejected",
    "delete_person_defect",
    "delete_person_retry",
    "delete_person_deleted_default",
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
    "create_task_created",
    "create_task_provider_rejected",
    "create_task_uncertain",
    "create_task_defect",
    "create_task_retry",
    "create_task_created_default",
    "list_tasks_listed",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_listed_default",
    "update_task_updated",
    "update_task_not_found",
    "update_task_provider_rejected",
    "update_task_defect",
    "update_task_retry",
    "update_task_updated_default",
    "delete_task_deleted",
    "delete_task_not_found",
    "delete_task_provider_rejected",
    "delete_task_defect",
    "delete_task_retry",
    "delete_task_deleted_default",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_found_default",
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_uncertain",
    "create_project_defect",
    "create_project_retry",
    "create_project_created_default",
    "list_projects_listed",
    "list_projects_provider_rejected",
    "list_projects_invalid_response",
    "list_projects_defect",
    "list_projects_retry",
    "list_projects_listed_default",
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_defect",
    "update_project_retry",
    "update_project_updated_default",
    "delete_project_deleted",
    "delete_project_not_found",
    "delete_project_provider_rejected",
    "delete_project_defect",
    "delete_project_retry",
    "delete_project_deleted_default",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_found_default",
    "create_opportunity_created",
    "create_opportunity_provider_rejected",
    "create_opportunity_uncertain",
    "create_opportunity_defect",
    "create_opportunity_retry",
    "create_opportunity_created_default",
    "list_opportunities_listed",
    "list_opportunities_provider_rejected",
    "list_opportunities_invalid_response",
    "list_opportunities_defect",
    "list_opportunities_retry",
    "list_opportunities_listed_default",
    "update_opportunity_updated",
    "update_opportunity_not_found",
    "update_opportunity_provider_rejected",
    "update_opportunity_defect",
    "update_opportunity_retry",
    "update_opportunity_updated_default",
    "delete_opportunity_deleted",
    "delete_opportunity_not_found",
    "delete_opportunity_provider_rejected",
    "delete_opportunity_defect",
    "delete_opportunity_retry",
    "delete_opportunity_deleted_default",
    "get_opportunity_found",
    "get_opportunity_not_found",
    "get_opportunity_provider_rejected",
    "get_opportunity_invalid_response",
    "get_opportunity_defect",
    "get_opportunity_retry",
    "get_opportunity_found_default",
    "create_lead_created",
    "create_lead_provider_rejected",
    "create_lead_uncertain",
    "create_lead_defect",
    "create_lead_retry",
    "create_lead_created_default",
    "list_leads_listed",
    "list_leads_provider_rejected",
    "list_leads_invalid_response",
    "list_leads_defect",
    "list_leads_retry",
    "list_leads_listed_default",
    "update_lead_updated",
    "update_lead_not_found",
    "update_lead_provider_rejected",
    "update_lead_defect",
    "update_lead_retry",
    "update_lead_updated_default",
    "delete_lead_deleted",
    "delete_lead_not_found",
    "delete_lead_provider_rejected",
    "delete_lead_defect",
    "delete_lead_retry",
    "delete_lead_deleted_default",
    "get_lead_found",
    "get_lead_not_found",
    "get_lead_provider_rejected",
    "get_lead_invalid_response",
    "get_lead_defect",
    "get_lead_retry",
    "get_lead_found_default",
]
