# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancelDeploymentInput, CreateProjectInput, DeleteDeploymentInput, DeleteProjectInput, DeletedDeployment, DeletedProject, Deployment, DeploymentsPage, GetDeploymentInput, GetProjectInput, ListDeploymentsInput, ListProjectDomainsInput, ListProjectsInput, Pagination, Project, ProjectDomain, ProjectDomainInput, ProjectDomainsPage, ProjectDomainsPagePagination, ProjectsPage, ProjectsPagePagination, RemovedProjectDomain, UpdateProjectDomainInput, UpdateProjectInput
from .definitions import CONNECTOR_ID, ADDED, ADD_PROJECT_DOMAIN_DEFINITION, CANCELED, CANCEL_DEPLOYMENT_DEFINITION, CREATED, CREATE_PROJECT_DEFINITION, DEFECT, DELETED, DELETE_DEPLOYMENT_DEFINITION, DELETE_PROJECT_DEFINITION, FOUND, GET_DEPLOYMENT_DEFINITION, GET_PROJECT_DEFINITION, GET_PROJECT_DOMAIN_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DEPLOYMENTS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_DOMAINS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_PROJECT_DOMAIN_DEFINITION, UNCERTAIN, UPDATED, UPDATE_PROJECT_DEFINITION, UPDATE_PROJECT_DOMAIN_DEFINITION, VERIFIED, VERIFY_PROJECT_DOMAIN_DEFINITION

def list_deployments_listed(value: DeploymentsPage, failure: Failure | None = None) -> Case[DeploymentsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_deployments_listed, '__module__', "dex_connectors.vercel.vercelmock")

def list_deployments_provider_rejected(value: DeploymentsPage, failure: Failure | None = None) -> Case[DeploymentsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_deployments_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def list_deployments_invalid_response(value: DeploymentsPage, failure: Failure | None = None) -> Case[DeploymentsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_deployments_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def list_deployments_defect(value: DeploymentsPage, failure: Failure | None = None) -> Case[DeploymentsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_deployments_defect, '__module__', "dex_connectors.vercel.vercelmock")

def list_deployments_retry(failure: Failure, after_seconds: float = 0) -> Case[DeploymentsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_deployments_retry, '__module__', "dex_connectors.vercel.vercelmock")

def list_deployments_listed_default() -> Case[DeploymentsPage]:
    return Case.branch_result(LISTED, DeploymentsPage(deployments=(Deployment(uid='dpl_meridian1', name='meridian-web', url='meridian-web.vercel.app', state='READY', created=1761436800000),), pagination=Pagination(next=None)))

setattr(list_deployments_listed_default, '__module__', "dex_connectors.vercel.vercelmock")

def get_deployment_found(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_deployment_found, '__module__', "dex_connectors.vercel.vercelmock")

def get_deployment_not_found(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_deployment_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def get_deployment_provider_rejected(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_deployment_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def get_deployment_invalid_response(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_deployment_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def get_deployment_defect(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_deployment_defect, '__module__', "dex_connectors.vercel.vercelmock")

def get_deployment_retry(failure: Failure, after_seconds: float = 0) -> Case[Deployment]:
    return Case.retry(failure, after_seconds)

setattr(get_deployment_retry, '__module__', "dex_connectors.vercel.vercelmock")

def get_deployment_found_default() -> Case[Deployment]:
    return Case.branch_result(FOUND, Deployment(uid='dpl_meridian1', name='meridian-web', url='meridian-web.vercel.app', state='READY', created=1761436800000))

setattr(get_deployment_found_default, '__module__', "dex_connectors.vercel.vercelmock")

def cancel_deployment_canceled(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(CANCELED, value, failure)

setattr(cancel_deployment_canceled, '__module__', "dex_connectors.vercel.vercelmock")

def cancel_deployment_not_found(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_deployment_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def cancel_deployment_provider_rejected(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_deployment_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def cancel_deployment_invalid_response(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_deployment_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def cancel_deployment_defect(value: Deployment, failure: Failure | None = None) -> Case[Deployment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_deployment_defect, '__module__', "dex_connectors.vercel.vercelmock")

def cancel_deployment_retry(failure: Failure, after_seconds: float = 0) -> Case[Deployment]:
    return Case.retry(failure, after_seconds)

setattr(cancel_deployment_retry, '__module__', "dex_connectors.vercel.vercelmock")

def cancel_deployment_canceled_default() -> Case[Deployment]:
    return Case.branch_result(CANCELED, Deployment(uid='dpl_meridian1', name='meridian-web', ready_state='CANCELED'))

setattr(cancel_deployment_canceled_default, '__module__', "dex_connectors.vercel.vercelmock")

def delete_deployment_deleted(value: DeletedDeployment, failure: Failure | None = None) -> Case[DeletedDeployment]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_deployment_deleted, '__module__', "dex_connectors.vercel.vercelmock")

def delete_deployment_provider_rejected(value: DeletedDeployment, failure: Failure | None = None) -> Case[DeletedDeployment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_deployment_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def delete_deployment_defect(value: DeletedDeployment, failure: Failure | None = None) -> Case[DeletedDeployment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_deployment_defect, '__module__', "dex_connectors.vercel.vercelmock")

def delete_deployment_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedDeployment]:
    return Case.retry(failure, after_seconds)

setattr(delete_deployment_retry, '__module__', "dex_connectors.vercel.vercelmock")

def delete_deployment_deleted_default() -> Case[DeletedDeployment]:
    return Case.branch_result(DELETED, DeletedDeployment(deployment_id='dpl_meridian1'))

setattr(delete_deployment_deleted_default, '__module__', "dex_connectors.vercel.vercelmock")

def list_projects_listed(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_projects_listed, '__module__', "dex_connectors.vercel.vercelmock")

def list_projects_provider_rejected(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_projects_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def list_projects_invalid_response(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_projects_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def list_projects_defect(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_projects_defect, '__module__', "dex_connectors.vercel.vercelmock")

def list_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_projects_retry, '__module__', "dex_connectors.vercel.vercelmock")

def list_projects_listed_default() -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, ProjectsPage(projects=(Project(id='prj_meridian1', name='meridian-web'),), pagination=ProjectsPagePagination(next=None)))

setattr(list_projects_listed_default, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_found_default() -> Case[Project]:
    return Case.branch_result(FOUND, Project(id='prj_meridian1', name='meridian-web'))

setattr(get_project_found_default, '__module__', "dex_connectors.vercel.vercelmock")

def create_project_created(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_project_created, '__module__', "dex_connectors.vercel.vercelmock")

def create_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_project_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def create_project_uncertain(value: Project, failure: Failure) -> Case[Project]:
    return Case.uncertain(value, failure)

setattr(create_project_uncertain, '__module__', "dex_connectors.vercel.vercelmock")

def create_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_project_defect, '__module__', "dex_connectors.vercel.vercelmock")

def create_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(create_project_retry, '__module__', "dex_connectors.vercel.vercelmock")

def create_project_created_default() -> Case[Project]:
    return Case.branch_result(CREATED, Project(id='prj_meridian1', name='meridian-web'))

setattr(create_project_created_default, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_updated(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_updated, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_project_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_defect, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(update_project_retry, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_updated_default() -> Case[Project]:
    return Case.branch_result(UPDATED, Project(id='prj_meridian1', name='meridian-renamed'))

setattr(update_project_updated_default, '__module__', "dex_connectors.vercel.vercelmock")

def delete_project_deleted(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_project_deleted, '__module__', "dex_connectors.vercel.vercelmock")

def delete_project_provider_rejected(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_project_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def delete_project_defect(value: DeletedProject, failure: Failure | None = None) -> Case[DeletedProject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_project_defect, '__module__', "dex_connectors.vercel.vercelmock")

def delete_project_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedProject]:
    return Case.retry(failure, after_seconds)

setattr(delete_project_retry, '__module__', "dex_connectors.vercel.vercelmock")

def delete_project_deleted_default() -> Case[DeletedProject]:
    return Case.branch_result(DELETED, DeletedProject(project_id='prj_meridian1'))

setattr(delete_project_deleted_default, '__module__', "dex_connectors.vercel.vercelmock")

def list_project_domains_listed(value: ProjectDomainsPage, failure: Failure | None = None) -> Case[ProjectDomainsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_project_domains_listed, '__module__', "dex_connectors.vercel.vercelmock")

def list_project_domains_not_found(value: ProjectDomainsPage, failure: Failure | None = None) -> Case[ProjectDomainsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_project_domains_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def list_project_domains_provider_rejected(value: ProjectDomainsPage, failure: Failure | None = None) -> Case[ProjectDomainsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_project_domains_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def list_project_domains_invalid_response(value: ProjectDomainsPage, failure: Failure | None = None) -> Case[ProjectDomainsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_project_domains_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def list_project_domains_defect(value: ProjectDomainsPage, failure: Failure | None = None) -> Case[ProjectDomainsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_project_domains_defect, '__module__', "dex_connectors.vercel.vercelmock")

def list_project_domains_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectDomainsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_project_domains_retry, '__module__', "dex_connectors.vercel.vercelmock")

def list_project_domains_listed_default() -> Case[ProjectDomainsPage]:
    return Case.branch_result(LISTED, ProjectDomainsPage(domains=(ProjectDomain(name='meridian.example.com', project_id='prj_meridian1', verified=True),), pagination=ProjectDomainsPagePagination(next=None)))

setattr(list_project_domains_listed_default, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_domain_found(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_domain_found, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_domain_not_found(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_domain_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_domain_provider_rejected(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_domain_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_domain_invalid_response(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_domain_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_domain_defect(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_domain_defect, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectDomain]:
    return Case.retry(failure, after_seconds)

setattr(get_project_domain_retry, '__module__', "dex_connectors.vercel.vercelmock")

def get_project_domain_found_default() -> Case[ProjectDomain]:
    return Case.branch_result(FOUND, ProjectDomain(name='meridian.example.com', project_id='prj_meridian1', verified=True))

setattr(get_project_domain_found_default, '__module__', "dex_connectors.vercel.vercelmock")

def add_project_domain_added(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_project_domain_added, '__module__', "dex_connectors.vercel.vercelmock")

def add_project_domain_provider_rejected(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_project_domain_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def add_project_domain_uncertain(value: ProjectDomain, failure: Failure) -> Case[ProjectDomain]:
    return Case.uncertain(value, failure)

setattr(add_project_domain_uncertain, '__module__', "dex_connectors.vercel.vercelmock")

def add_project_domain_defect(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_project_domain_defect, '__module__', "dex_connectors.vercel.vercelmock")

def add_project_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectDomain]:
    return Case.retry(failure, after_seconds)

setattr(add_project_domain_retry, '__module__', "dex_connectors.vercel.vercelmock")

def add_project_domain_added_default() -> Case[ProjectDomain]:
    return Case.branch_result(ADDED, ProjectDomain(name='meridian.example.com', project_id='prj_meridian1', verified=False))

setattr(add_project_domain_added_default, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_domain_updated(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_domain_updated, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_domain_not_found(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_domain_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_domain_provider_rejected(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_domain_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_domain_invalid_response(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_project_domain_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_domain_defect(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_domain_defect, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectDomain]:
    return Case.retry(failure, after_seconds)

setattr(update_project_domain_retry, '__module__', "dex_connectors.vercel.vercelmock")

def update_project_domain_updated_default() -> Case[ProjectDomain]:
    return Case.branch_result(UPDATED, ProjectDomain(name='meridian.example.com', project_id='prj_meridian1', git_branch='staging', verified=True))

setattr(update_project_domain_updated_default, '__module__', "dex_connectors.vercel.vercelmock")

def remove_project_domain_removed(value: RemovedProjectDomain, failure: Failure | None = None) -> Case[RemovedProjectDomain]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_project_domain_removed, '__module__', "dex_connectors.vercel.vercelmock")

def remove_project_domain_provider_rejected(value: RemovedProjectDomain, failure: Failure | None = None) -> Case[RemovedProjectDomain]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_project_domain_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def remove_project_domain_defect(value: RemovedProjectDomain, failure: Failure | None = None) -> Case[RemovedProjectDomain]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_project_domain_defect, '__module__', "dex_connectors.vercel.vercelmock")

def remove_project_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[RemovedProjectDomain]:
    return Case.retry(failure, after_seconds)

setattr(remove_project_domain_retry, '__module__', "dex_connectors.vercel.vercelmock")

def remove_project_domain_removed_default() -> Case[RemovedProjectDomain]:
    return Case.branch_result(REMOVED, RemovedProjectDomain(project_id='prj_meridian1', name='meridian.example.com'))

setattr(remove_project_domain_removed_default, '__module__', "dex_connectors.vercel.vercelmock")

def verify_project_domain_verified(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(VERIFIED, value, failure)

setattr(verify_project_domain_verified, '__module__', "dex_connectors.vercel.vercelmock")

def verify_project_domain_not_found(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(verify_project_domain_not_found, '__module__', "dex_connectors.vercel.vercelmock")

def verify_project_domain_provider_rejected(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(verify_project_domain_provider_rejected, '__module__', "dex_connectors.vercel.vercelmock")

def verify_project_domain_invalid_response(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(verify_project_domain_invalid_response, '__module__', "dex_connectors.vercel.vercelmock")

def verify_project_domain_defect(value: ProjectDomain, failure: Failure | None = None) -> Case[ProjectDomain]:
    return Case.branch_result(DEFECT, value, failure)

setattr(verify_project_domain_defect, '__module__', "dex_connectors.vercel.vercelmock")

def verify_project_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectDomain]:
    return Case.retry(failure, after_seconds)

setattr(verify_project_domain_retry, '__module__', "dex_connectors.vercel.vercelmock")

def verify_project_domain_verified_default() -> Case[ProjectDomain]:
    return Case.branch_result(VERIFIED, ProjectDomain(name='meridian.example.com', project_id='prj_meridian1', verified=True))

setattr(verify_project_domain_verified_default, '__module__', "dex_connectors.vercel.vercelmock")


class Mock:

    def __init__(self, connection_name: str = "vercel") -> None:
        self.list_deployments_script: Query[ListDeploymentsInput, DeploymentsPage] = Query(LIST_DEPLOYMENTS_DEFINITION)
        self.list_deployments_script.default(list_deployments_listed_default())
        self.get_deployment_script: Query[GetDeploymentInput, Deployment] = Query(GET_DEPLOYMENT_DEFINITION)
        self.get_deployment_script.default(get_deployment_found_default())
        self.cancel_deployment_script: Mutation[CancelDeploymentInput, Deployment] = Mutation(CANCEL_DEPLOYMENT_DEFINITION)
        self.cancel_deployment_script.default(cancel_deployment_canceled_default())
        self.delete_deployment_script: Mutation[DeleteDeploymentInput, DeletedDeployment] = Mutation(DELETE_DEPLOYMENT_DEFINITION)
        self.delete_deployment_script.default(delete_deployment_deleted_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectsPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_listed_default())
        self.get_project_script: Query[GetProjectInput, Project] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.create_project_script: Mutation[CreateProjectInput, Project] = Mutation(CREATE_PROJECT_DEFINITION)
        self.create_project_script.default(create_project_created_default())
        self.update_project_script: Mutation[UpdateProjectInput, Project] = Mutation(UPDATE_PROJECT_DEFINITION)
        self.update_project_script.default(update_project_updated_default())
        self.delete_project_script: Mutation[DeleteProjectInput, DeletedProject] = Mutation(DELETE_PROJECT_DEFINITION)
        self.delete_project_script.default(delete_project_deleted_default())
        self.list_project_domains_script: Query[ListProjectDomainsInput, ProjectDomainsPage] = Query(LIST_PROJECT_DOMAINS_DEFINITION)
        self.list_project_domains_script.default(list_project_domains_listed_default())
        self.get_project_domain_script: Query[ProjectDomainInput, ProjectDomain] = Query(GET_PROJECT_DOMAIN_DEFINITION)
        self.get_project_domain_script.default(get_project_domain_found_default())
        self.add_project_domain_script: Mutation[ProjectDomainInput, ProjectDomain] = Mutation(ADD_PROJECT_DOMAIN_DEFINITION)
        self.add_project_domain_script.default(add_project_domain_added_default())
        self.update_project_domain_script: Mutation[UpdateProjectDomainInput, ProjectDomain] = Mutation(UPDATE_PROJECT_DOMAIN_DEFINITION)
        self.update_project_domain_script.default(update_project_domain_updated_default())
        self.remove_project_domain_script: Mutation[ProjectDomainInput, RemovedProjectDomain] = Mutation(REMOVE_PROJECT_DOMAIN_DEFINITION)
        self.remove_project_domain_script.default(remove_project_domain_removed_default())
        self.verify_project_domain_script: Mutation[ProjectDomainInput, ProjectDomain] = Mutation(VERIFY_PROJECT_DOMAIN_DEFINITION)
        self.verify_project_domain_script.default(verify_project_domain_verified_default())
        self._connection = new_connection_with_operations(
            list_deployments=self.list_deployments_script,
            get_deployment=self.get_deployment_script,
            cancel_deployment=self.cancel_deployment_script,
            delete_deployment=self.delete_deployment_script,
            list_projects=self.list_projects_script,
            get_project=self.get_project_script,
            create_project=self.create_project_script,
            update_project=self.update_project_script,
            delete_project=self.delete_project_script,
            list_project_domains=self.list_project_domains_script,
            get_project_domain=self.get_project_domain_script,
            add_project_domain=self.add_project_domain_script,
            update_project_domain=self.update_project_domain_script,
            remove_project_domain=self.remove_project_domain_script,
            verify_project_domain=self.verify_project_domain_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.vercel.vercelmock")

__all__ = [
    "Mock",
    "list_deployments_listed",
    "list_deployments_provider_rejected",
    "list_deployments_invalid_response",
    "list_deployments_defect",
    "list_deployments_retry",
    "list_deployments_listed_default",
    "get_deployment_found",
    "get_deployment_not_found",
    "get_deployment_provider_rejected",
    "get_deployment_invalid_response",
    "get_deployment_defect",
    "get_deployment_retry",
    "get_deployment_found_default",
    "cancel_deployment_canceled",
    "cancel_deployment_not_found",
    "cancel_deployment_provider_rejected",
    "cancel_deployment_invalid_response",
    "cancel_deployment_defect",
    "cancel_deployment_retry",
    "cancel_deployment_canceled_default",
    "delete_deployment_deleted",
    "delete_deployment_provider_rejected",
    "delete_deployment_defect",
    "delete_deployment_retry",
    "delete_deployment_deleted_default",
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
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_uncertain",
    "create_project_defect",
    "create_project_retry",
    "create_project_created_default",
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_invalid_response",
    "update_project_defect",
    "update_project_retry",
    "update_project_updated_default",
    "delete_project_deleted",
    "delete_project_provider_rejected",
    "delete_project_defect",
    "delete_project_retry",
    "delete_project_deleted_default",
    "list_project_domains_listed",
    "list_project_domains_not_found",
    "list_project_domains_provider_rejected",
    "list_project_domains_invalid_response",
    "list_project_domains_defect",
    "list_project_domains_retry",
    "list_project_domains_listed_default",
    "get_project_domain_found",
    "get_project_domain_not_found",
    "get_project_domain_provider_rejected",
    "get_project_domain_invalid_response",
    "get_project_domain_defect",
    "get_project_domain_retry",
    "get_project_domain_found_default",
    "add_project_domain_added",
    "add_project_domain_provider_rejected",
    "add_project_domain_uncertain",
    "add_project_domain_defect",
    "add_project_domain_retry",
    "add_project_domain_added_default",
    "update_project_domain_updated",
    "update_project_domain_not_found",
    "update_project_domain_provider_rejected",
    "update_project_domain_invalid_response",
    "update_project_domain_defect",
    "update_project_domain_retry",
    "update_project_domain_updated_default",
    "remove_project_domain_removed",
    "remove_project_domain_provider_rejected",
    "remove_project_domain_defect",
    "remove_project_domain_retry",
    "remove_project_domain_removed_default",
    "verify_project_domain_verified",
    "verify_project_domain_not_found",
    "verify_project_domain_provider_rejected",
    "verify_project_domain_invalid_response",
    "verify_project_domain_defect",
    "verify_project_domain_retry",
    "verify_project_domain_verified_default",
]
