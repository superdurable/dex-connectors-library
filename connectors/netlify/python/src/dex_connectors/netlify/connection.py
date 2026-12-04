# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Netlify connection and project credential binding."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Mutation
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import new_project_connection as _project_connection
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import LIST_DEPLOYS_DEFINITION as LIST_DEPLOYS_DEFINITION
from .client import LIST_SITES_DEFINITION as LIST_SITES_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import (
    CancelDeployInput,
    DeletedSite,
    DeleteSiteInput,
    Deploy,
    GetDeployInput,
    GetSiteInput,
    Site,
)
from .models import DeploysPage as DeploysPage
from .models import ListDeploysInput as ListDeploysInput
from .models import ListSitesInput as ListSitesInput
from .models import SitesPage as SitesPage


class Connection(_GeneratedConnection):
    """Named Netlify binding. The two original listing operations remain positional."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        list_sites: Query[ListSitesInput, SitesPage],
        list_deploys: Query[ListDeploysInput, DeploysPage],
        client: Client | None = None,
        *,
        get_site: Query[GetSiteInput, Site] | None = None,
        get_deploy: Query[GetDeployInput, Deploy] | None = None,
        delete_site: Mutation[DeleteSiteInput, DeletedSite] | None = None,
        cancel_deploy: Mutation[CancelDeployInput, Deploy] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_sites is None or list_deploys is None:
            raise ValueError("Netlify listing operations and reference are required")
        if (
            list_sites.definition().operation != LIST_SITES_DEFINITION.operation
            or list_deploys.definition().operation != LIST_DEPLOYS_DEFINITION.operation
        ):
            raise ValueError("incorrect listing operation identity")
        self.reference = reference
        self._client = client
        self._list_sites = list_sites
        self._list_deploys = list_deploys
        if get_site is None and client is not None:
            get_site = client.get_site()
        if get_site is not None:
            if get_site.definition().operation != definitions.GET_SITE_DEFINITION.operation:
                raise ValueError("incorrect get_site binding")
            self._get_site = get_site
        if get_deploy is None and client is not None:
            get_deploy = client.get_deploy()
        if get_deploy is not None:
            if get_deploy.definition().operation != definitions.GET_DEPLOY_DEFINITION.operation:
                raise ValueError("incorrect get_deploy binding")
            self._get_deploy = get_deploy
        if delete_site is None and client is not None:
            delete_site = client.delete_site()
        if delete_site is not None:
            if delete_site.definition().operation != definitions.DELETE_SITE_DEFINITION.operation:
                raise ValueError("incorrect delete_site binding")
            self._delete_site = delete_site
        if cancel_deploy is None and client is not None:
            cancel_deploy = client.cancel_deploy()
        if cancel_deploy is not None:
            if cancel_deploy.definition().operation != definitions.CANCEL_DEPLOY_DEFINITION.operation:
                raise ValueError("incorrect cancel_deploy binding")
            self._cancel_deploy = cancel_deploy

    def get_site(self) -> Query[GetSiteInput, Site]:
        """Return the GetSite binding when supplied."""
        if not hasattr(self, "_get_site"):
            raise ValueError("get_site is not bound to this Netlify connection")
        return super().get_site()

    def get_deploy(self) -> Query[GetDeployInput, Deploy]:
        """Return the GetDeploy binding when supplied."""
        if not hasattr(self, "_get_deploy"):
            raise ValueError("get_deploy is not bound to this Netlify connection")
        return super().get_deploy()

    def delete_site(self) -> Mutation[DeleteSiteInput, DeletedSite]:
        """Return the DeleteSite binding when supplied."""
        if not hasattr(self, "_delete_site"):
            raise ValueError("delete_site is not bound to this Netlify connection")
        return super().delete_site()

    def cancel_deploy(self) -> Mutation[CancelDeployInput, Deploy]:
        """Return the CancelDeploy binding when supplied."""
        if not hasattr(self, "_cancel_deploy"):
            raise ValueError("cancel_deploy is not bound to this Netlify connection")
        return super().cancel_deploy()


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind each operation to the supplied Netlify client."""
    if client is None:
        raise ValueError("Netlify client is required")
    return Connection(reference, client.list_sites(), client.list_deploys(), client)


def new_connection_with_operations(
    list_sites: Query[ListSitesInput, SitesPage],
    list_deploys: Query[ListDeploysInput, DeploysPage],
    reference: ConnectionRef,
    *,
    get_site: Query[GetSiteInput, Site] | None = None,
    get_deploy: Query[GetDeployInput, Deploy] | None = None,
    delete_site: Mutation[DeleteSiteInput, DeletedSite] | None = None,
    cancel_deploy: Mutation[CancelDeployInput, Deploy] | None = None,
) -> Connection:
    """Bind individual operations to a logical Netlify connection."""
    return Connection(
        reference,
        list_sites,
        list_deploys,
        get_site=get_site,
        get_deploy=get_deploy,
        delete_site=delete_site,
        cancel_deploy=cancel_deploy,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load Netlify configuration and bind the owned client for the named connection."""
    bound = _project_connection(project, connection_name, http_client)
    assert bound._client is not None
    return new_connection(bound._client, bound.reference)
