# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_DEPLOY_DEFINITION, DELETE_SITE_DEFINITION, GET_DEPLOY_DEFINITION, GET_SITE_DEFINITION, LIST_DEPLOYS_DEFINITION, LIST_SITES_DEFINITION
from ..models import CancelDeployInput, DeleteSiteInput, DeletedSite, Deploy, DeploysPage, GetDeployInput, GetSiteInput, ListDeploysInput, ListSitesInput, Site, SitesPage

class Connection:

    __slots__ = ('_list_sites', '_list_deploys', '_get_site', '_get_deploy', '_delete_site', '_cancel_deploy', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_sites: Query[ListSitesInput, SitesPage],
        list_deploys: Query[ListDeploysInput, DeploysPage],
        get_site: Query[GetSiteInput, Site],
        get_deploy: Query[GetDeployInput, Deploy],
        delete_site: Mutation[DeleteSiteInput, DeletedSite],
        cancel_deploy: Mutation[CancelDeployInput, Deploy],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_sites is None or list_deploys is None or get_site is None or get_deploy is None or delete_site is None or cancel_deploy is None:
            raise ValueError("Netlify connection provider and operations are required")
        if list_sites.definition().operation != LIST_SITES_DEFINITION.operation:
            raise ValueError("Netlify connection operation identity differs")
        if list_deploys.definition().operation != LIST_DEPLOYS_DEFINITION.operation:
            raise ValueError("Netlify connection operation identity differs")
        if get_site.definition().operation != GET_SITE_DEFINITION.operation:
            raise ValueError("Netlify connection operation identity differs")
        if get_deploy.definition().operation != GET_DEPLOY_DEFINITION.operation:
            raise ValueError("Netlify connection operation identity differs")
        if delete_site.definition().operation != DELETE_SITE_DEFINITION.operation:
            raise ValueError("Netlify connection operation identity differs")
        if cancel_deploy.definition().operation != CANCEL_DEPLOY_DEFINITION.operation:
            raise ValueError("Netlify connection operation identity differs")
        self.reference = reference
        self._list_sites = list_sites
        self._list_deploys = list_deploys
        self._get_site = get_site
        self._get_deploy = get_deploy
        self._delete_site = delete_site
        self._cancel_deploy = cancel_deploy
        self._client = client

    def list_sites(self) -> Query[ListSitesInput, SitesPage]:
        return self._list_sites

    def list_deploys(self) -> Query[ListDeploysInput, DeploysPage]:
        return self._list_deploys

    def get_site(self) -> Query[GetSiteInput, Site]:
        return self._get_site

    def get_deploy(self) -> Query[GetDeployInput, Deploy]:
        return self._get_deploy

    def delete_site(self) -> Mutation[DeleteSiteInput, DeletedSite]:
        return self._delete_site

    def cancel_deploy(self) -> Mutation[CancelDeployInput, Deploy]:
        return self._cancel_deploy

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "netlify.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Netlify connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.netlify.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Netlify client is required")
    return Connection(reference, client.list_sites(), client.list_deploys(), client.get_site(), client.get_deploy(), client.delete_site(), client.cancel_deploy(), client)

setattr(new_connection, '__module__', 'dex_connectors.netlify.connection')


def new_connection_with_operations(
    list_sites: Query[ListSitesInput, SitesPage],
    list_deploys: Query[ListDeploysInput, DeploysPage],
    get_site: Query[GetSiteInput, Site],
    get_deploy: Query[GetDeployInput, Deploy],
    delete_site: Mutation[DeleteSiteInput, DeletedSite],
    cancel_deploy: Mutation[CancelDeployInput, Deploy],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_sites, list_deploys, get_site, get_deploy, delete_site, cancel_deploy)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.netlify.connection')


class CredentialMaterialError(ValueError):
    "Stored Netlify credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Netlify stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("Netlify stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Netlify credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Netlify credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Netlify connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Netlify project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Netlify project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.netlify.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Netlify configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Netlify configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Netlify configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Netlify configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
