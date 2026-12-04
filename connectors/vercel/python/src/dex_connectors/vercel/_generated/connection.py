# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_PROJECT_DOMAIN_DEFINITION, CANCEL_DEPLOYMENT_DEFINITION, CREATE_PROJECT_DEFINITION, DELETE_DEPLOYMENT_DEFINITION, DELETE_PROJECT_DEFINITION, GET_DEPLOYMENT_DEFINITION, GET_PROJECT_DEFINITION, GET_PROJECT_DOMAIN_DEFINITION, LIST_DEPLOYMENTS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_DOMAINS_DEFINITION, REMOVE_PROJECT_DOMAIN_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_PROJECT_DOMAIN_DEFINITION, VERIFY_PROJECT_DOMAIN_DEFINITION
from ..models import CancelDeploymentInput, CreateProjectInput, DeleteDeploymentInput, DeleteProjectInput, DeletedDeployment, DeletedProject, Deployment, DeploymentsPage, GetDeploymentInput, GetProjectInput, ListDeploymentsInput, ListProjectDomainsInput, ListProjectsInput, Project, ProjectDomain, ProjectDomainInput, ProjectDomainsPage, ProjectsPage, RemovedProjectDomain, UpdateProjectDomainInput, UpdateProjectInput

class Connection:

    __slots__ = ('_list_deployments', '_get_deployment', '_cancel_deployment', '_delete_deployment', '_list_projects', '_get_project', '_create_project', '_update_project', '_delete_project', '_list_project_domains', '_get_project_domain', '_add_project_domain', '_update_project_domain', '_remove_project_domain', '_verify_project_domain', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_deployments: Query[ListDeploymentsInput, DeploymentsPage],
        get_deployment: Query[GetDeploymentInput, Deployment],
        cancel_deployment: Mutation[CancelDeploymentInput, Deployment],
        delete_deployment: Mutation[DeleteDeploymentInput, DeletedDeployment],
        list_projects: Query[ListProjectsInput, ProjectsPage],
        get_project: Query[GetProjectInput, Project],
        create_project: Mutation[CreateProjectInput, Project],
        update_project: Mutation[UpdateProjectInput, Project],
        delete_project: Mutation[DeleteProjectInput, DeletedProject],
        list_project_domains: Query[ListProjectDomainsInput, ProjectDomainsPage],
        get_project_domain: Query[ProjectDomainInput, ProjectDomain],
        add_project_domain: Mutation[ProjectDomainInput, ProjectDomain],
        update_project_domain: Mutation[UpdateProjectDomainInput, ProjectDomain],
        remove_project_domain: Mutation[ProjectDomainInput, RemovedProjectDomain],
        verify_project_domain: Mutation[ProjectDomainInput, ProjectDomain],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_deployments is None or get_deployment is None or cancel_deployment is None or delete_deployment is None or list_projects is None or get_project is None or create_project is None or update_project is None or delete_project is None or list_project_domains is None or get_project_domain is None or add_project_domain is None or update_project_domain is None or remove_project_domain is None or verify_project_domain is None:
            raise ValueError("Vercel connection provider and operations are required")
        if list_deployments.definition().operation != LIST_DEPLOYMENTS_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if get_deployment.definition().operation != GET_DEPLOYMENT_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if cancel_deployment.definition().operation != CANCEL_DEPLOYMENT_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if delete_deployment.definition().operation != DELETE_DEPLOYMENT_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if create_project.definition().operation != CREATE_PROJECT_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if update_project.definition().operation != UPDATE_PROJECT_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if delete_project.definition().operation != DELETE_PROJECT_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if list_project_domains.definition().operation != LIST_PROJECT_DOMAINS_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if get_project_domain.definition().operation != GET_PROJECT_DOMAIN_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if add_project_domain.definition().operation != ADD_PROJECT_DOMAIN_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if update_project_domain.definition().operation != UPDATE_PROJECT_DOMAIN_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if remove_project_domain.definition().operation != REMOVE_PROJECT_DOMAIN_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        if verify_project_domain.definition().operation != VERIFY_PROJECT_DOMAIN_DEFINITION.operation:
            raise ValueError("Vercel connection operation identity differs")
        self.reference = reference
        self._list_deployments = list_deployments
        self._get_deployment = get_deployment
        self._cancel_deployment = cancel_deployment
        self._delete_deployment = delete_deployment
        self._list_projects = list_projects
        self._get_project = get_project
        self._create_project = create_project
        self._update_project = update_project
        self._delete_project = delete_project
        self._list_project_domains = list_project_domains
        self._get_project_domain = get_project_domain
        self._add_project_domain = add_project_domain
        self._update_project_domain = update_project_domain
        self._remove_project_domain = remove_project_domain
        self._verify_project_domain = verify_project_domain
        self._client = client

    def list_deployments(self) -> Query[ListDeploymentsInput, DeploymentsPage]:
        return self._list_deployments

    def get_deployment(self) -> Query[GetDeploymentInput, Deployment]:
        return self._get_deployment

    def cancel_deployment(self) -> Mutation[CancelDeploymentInput, Deployment]:
        return self._cancel_deployment

    def delete_deployment(self) -> Mutation[DeleteDeploymentInput, DeletedDeployment]:
        return self._delete_deployment

    def list_projects(self) -> Query[ListProjectsInput, ProjectsPage]:
        return self._list_projects

    def get_project(self) -> Query[GetProjectInput, Project]:
        return self._get_project

    def create_project(self) -> Mutation[CreateProjectInput, Project]:
        return self._create_project

    def update_project(self) -> Mutation[UpdateProjectInput, Project]:
        return self._update_project

    def delete_project(self) -> Mutation[DeleteProjectInput, DeletedProject]:
        return self._delete_project

    def list_project_domains(self) -> Query[ListProjectDomainsInput, ProjectDomainsPage]:
        return self._list_project_domains

    def get_project_domain(self) -> Query[ProjectDomainInput, ProjectDomain]:
        return self._get_project_domain

    def add_project_domain(self) -> Mutation[ProjectDomainInput, ProjectDomain]:
        return self._add_project_domain

    def update_project_domain(self) -> Mutation[UpdateProjectDomainInput, ProjectDomain]:
        return self._update_project_domain

    def remove_project_domain(self) -> Mutation[ProjectDomainInput, RemovedProjectDomain]:
        return self._remove_project_domain

    def verify_project_domain(self) -> Mutation[ProjectDomainInput, ProjectDomain]:
        return self._verify_project_domain

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "vercel.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Vercel connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.vercel.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Vercel client is required")
    return Connection(reference, client.list_deployments(), client.get_deployment(), client.cancel_deployment(), client.delete_deployment(), client.list_projects(), client.get_project(), client.create_project(), client.update_project(), client.delete_project(), client.list_project_domains(), client.get_project_domain(), client.add_project_domain(), client.update_project_domain(), client.remove_project_domain(), client.verify_project_domain(), client)

setattr(new_connection, '__module__', 'dex_connectors.vercel.connection')


def new_connection_with_operations(
    list_deployments: Query[ListDeploymentsInput, DeploymentsPage],
    get_deployment: Query[GetDeploymentInput, Deployment],
    cancel_deployment: Mutation[CancelDeploymentInput, Deployment],
    delete_deployment: Mutation[DeleteDeploymentInput, DeletedDeployment],
    list_projects: Query[ListProjectsInput, ProjectsPage],
    get_project: Query[GetProjectInput, Project],
    create_project: Mutation[CreateProjectInput, Project],
    update_project: Mutation[UpdateProjectInput, Project],
    delete_project: Mutation[DeleteProjectInput, DeletedProject],
    list_project_domains: Query[ListProjectDomainsInput, ProjectDomainsPage],
    get_project_domain: Query[ProjectDomainInput, ProjectDomain],
    add_project_domain: Mutation[ProjectDomainInput, ProjectDomain],
    update_project_domain: Mutation[UpdateProjectDomainInput, ProjectDomain],
    remove_project_domain: Mutation[ProjectDomainInput, RemovedProjectDomain],
    verify_project_domain: Mutation[ProjectDomainInput, ProjectDomain],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_deployments, get_deployment, cancel_deployment, delete_deployment, list_projects, get_project, create_project, update_project, delete_project, list_project_domains, get_project_domain, add_project_domain, update_project_domain, remove_project_domain, verify_project_domain)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.vercel.connection')


class CredentialMaterialError(ValueError):
    "Stored Vercel credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Vercel stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("Vercel stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Vercel credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Vercel credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Vercel connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Vercel project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Vercel project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.vercel.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Vercel configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Vercel configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Vercel configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Vercel configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
