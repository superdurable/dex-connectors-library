# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# connectorctl: handwritten facade
"""Named ClickHouse connections, including table-only scripted bindings."""

from typing import Any, Protocol

import httpx
from dex_connectors.sdk import Call, ConnectionRef, Query, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ._generated.definitions import (
    CONNECTOR_ID,
    LIST_COLUMNS_DEFINITION,
    LIST_DATABASES_DEFINITION,
    LIST_TABLES_DEFINITION,
)
from .client import Client, Config, Credentials
from .models import (
    ColumnsPage,
    DatabasesPage,
    ListColumnsInput,
    ListDatabasesInput,
    ListTablesInput,
    TablesPage,
)


class _TransportOwner(Protocol):
    async def aclose(self) -> None: ...


class Connection:
    """Read-only operations and their nonserializable ClickHouse account binding."""

    __slots__ = ("_list_databases", "_list_columns", "_list_tables", "_client", "reference")

    def __init__(
        self,
        reference: ConnectionRef,
        list_tables: Query[ListTablesInput, TablesPage],
        client: _TransportOwner | None = None,
        *,
        list_databases: Query[ListDatabasesInput, DatabasesPage] | None = None,
        list_columns: Query[ListColumnsInput, ColumnsPage] | None = None,
    ) -> None:
        """Bind operations to a named connection and optionally own their transport."""
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_tables is None:
            raise ValueError("ClickHouse connection provider and operations are required")
        if list_tables.definition().operation != LIST_TABLES_DEFINITION.operation:
            raise ValueError("ClickHouse connection operation identity differs")
        if (
            list_databases is not None
            and list_databases.definition().operation != LIST_DATABASES_DEFINITION.operation
        ):
            raise ValueError("ClickHouse database operation identity differs")
        if (
            list_columns is not None
            and list_columns.definition().operation != LIST_COLUMNS_DEFINITION.operation
        ):
            raise ValueError("ClickHouse column operation identity differs")
        self._list_databases = list_databases
        self._list_columns = list_columns
        self.reference = reference
        self._list_tables = list_tables
        self._client = client

    def list_tables(self) -> Query[ListTablesInput, TablesPage]:
        """Return the bound table-name Query."""
        return self._list_tables

    def list_databases(self) -> Query[ListDatabasesInput, DatabasesPage]:
        """Return the database Query or report a missing binding at Step construction."""
        if self._list_databases is None:
            raise ValueError("listDatabases is not bound to this ClickHouse connection")
        return self._list_databases

    def list_columns(self) -> Query[ListColumnsInput, ColumnsPage]:
        """Return the columns Query or report a missing binding at Step construction."""
        if self._list_columns is None:
            raise ValueError("listColumns is not bound to this ClickHouse connection")
        return self._list_columns

    async def aclose(self) -> None:
        """Close the owned HTTP client after Worker shutdown."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "clickhouse.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("ClickHouse connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all metadata Queries to a client."""
    if client is None:
        raise ValueError("ClickHouse client is required")
    return Connection(
        reference,
        client.list_tables(),
        client,
        list_databases=client.list_databases(),
        list_columns=client.list_columns(),
    )


def new_connection_with_operations(
    list_tables: Query[ListTablesInput, TablesPage],
    reference: ConnectionRef,
    *,
    list_databases: Query[ListDatabasesInput, DatabasesPage] | None = None,
    list_columns: Query[ListColumnsInput, ColumnsPage] | None = None,
) -> Connection:
    """Bind scripted metadata operations to a named connection."""
    return Connection(reference, list_tables, list_databases=list_databases, list_columns=list_columns)


class _CredentialMaterialError(ValueError):
    "Stored ClickHouse credential material fails the connector credential checks, so no retry can succeed."


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise _CredentialMaterialError(
                "ClickHouse stored credential does not match the connector credential fields"
            )
        if set(material) - set(("username", "password")):
            raise _CredentialMaterialError(
                "ClickHouse stored credential does not match the connector credential fields"
            )
        username = material.get("username")
        if username is not None and not (isinstance(username, str)):
            raise _CredentialMaterialError("ClickHouse credential username has an invalid type")
        password = material.get("password")
        if password is not None and not (isinstance(password, str)):
            raise _CredentialMaterialError("ClickHouse credential password has an invalid type")
        if not username:
            raise _CredentialMaterialError("ClickHouse credential username is required")
        if not password:
            raise _CredentialMaterialError("ClickHouse credential password is required")
        return Credentials(username, SecretString(password))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind metadata Queries to the project endpoint and its current credentials."""
    if project is None:
        raise ValueError("ClickHouse connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("ClickHouse project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("ClickHouse project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("ClickHouse configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("ClickHouse configuration baseUrl has an invalid type")
        config_arguments["base_url"] = base_url
    else:
        raise ValueError("ClickHouse configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if type(timeout) is not int:
            raise ValueError("ClickHouse configuration timeout has an invalid type")
        config_arguments["timeout_seconds"] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if type(max_response_bytes) is not int:
            raise ValueError("ClickHouse configuration maxResponseBytes has an invalid type")
        config_arguments["max_response_bytes"] = max_response_bytes
    return Config(**config_arguments)
