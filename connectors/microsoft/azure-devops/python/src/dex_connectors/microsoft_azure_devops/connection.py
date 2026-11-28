# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Named Azure DevOps connections for provider clients and injected queries."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import connection as generated
from ._generated.definitions import (
    CONNECTOR_ID,
    GET_WORK_ITEM_DEFINITION,
    LIST_PROJECTS_DEFINITION,
    QUERY_WORK_ITEMS_DEFINITION,
)
from .client import Client
from .models import (
    GetWorkItemInput,
    ListProjectsInput,
    Projects,
    QueryWorkItemsInput,
    WorkItemIDs,
    WorkItemMetadata,
)


class Connection:
    """Bind queries to the named Azure DevOps connection outside Flow state."""

    __slots__ = ("reference", "_client", "_list_projects", "_get_work_item", "_query_work_items")

    def __init__(
        self,
        reference: ConnectionRef,
        list_projects: Query[ListProjectsInput, Projects],
        get_work_item: Query[GetWorkItemInput, WorkItemMetadata],
        client: Client | None = None,
        *,
        query_work_items: Query[QueryWorkItemsInput, WorkItemIDs] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_projects is None or get_work_item is None:
            raise ValueError("Azure DevOps connection provider and operations are required")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Azure DevOps connection operation identity differs")
        if get_work_item.definition().operation != GET_WORK_ITEM_DEFINITION.operation:
            raise ValueError("Azure DevOps connection operation identity differs")
        if (
            query_work_items is not None
            and query_work_items.definition().operation != QUERY_WORK_ITEMS_DEFINITION.operation
        ):
            raise ValueError("Azure DevOps connection operation identity differs")
        self.reference = reference
        self._client = client
        self._list_projects = list_projects
        self._get_work_item = get_work_item
        self._query_work_items = query_work_items

    def list_projects(self) -> Query[ListProjectsInput, Projects]:
        """Return the bound list projects query."""
        return self._list_projects

    def get_work_item(self) -> Query[GetWorkItemInput, WorkItemMetadata]:
        """Return the bound get work item query."""
        return self._get_work_item

    def query_work_items(self) -> Query[QueryWorkItemsInput, WorkItemIDs]:
        """Return the bound query work items query."""
        if self._query_work_items is None:
            raise ValueError("Supply query_work_items to bind this Step")
        return self._query_work_items

    async def aclose(self) -> None:
        """Close the bound client transport after Worker shutdown."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "microsoft_azure_devops.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Azure DevOps connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all provider queries and close their transport with the connection."""
    if client is None:
        raise ValueError("Azure DevOps client is required")
    return Connection(
        reference,
        client.list_projects(),
        client.get_work_item(),
        client,
        query_work_items=client.query_work_items(),
    )


def new_connection_with_operations(
    list_projects: Query[ListProjectsInput, Projects],
    get_work_item: Query[GetWorkItemInput, WorkItemMetadata],
    reference: ConnectionRef,
    *,
    query_work_items: Query[QueryWorkItemsInput, WorkItemIDs] | None = None,
) -> Connection:
    """Bind supplied queries while preserving existing positional bindings."""
    return Connection(reference, list_projects, get_work_item, query_work_items=query_work_items)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind the named project's renewable credential source to all provider queries."""
    bound = generated.new_project_connection(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.list_projects(),
        bound.get_work_item(),
        bound._client,
        query_work_items=bound.query_work_items(),
    )
