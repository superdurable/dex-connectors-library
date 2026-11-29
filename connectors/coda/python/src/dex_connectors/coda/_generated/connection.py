# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_DOC_DEFINITION, GET_ROW_DEFINITION, GET_TABLE_DEFINITION, LIST_COLUMNS_DEFINITION, LIST_DOCS_DEFINITION, LIST_ROWS_DEFINITION, LIST_TABLES_DEFINITION
from ..models import ColumnsPage, Doc, DocsPage, GetDocInput, GetRowInput, GetRowOutput, GetTableInput, ListColumnsInput, ListDocsInput, ListRowsInput, ListRowsOutput, ListTablesInput, Table, TablesPage

class Connection:

    __slots__ = ('_list_rows', '_get_row', '_list_docs', '_get_doc', '_list_tables', '_get_table', '_list_columns', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_rows: Query[ListRowsInput, ListRowsOutput],
        get_row: Query[GetRowInput, GetRowOutput],
        list_docs: Query[ListDocsInput, DocsPage],
        get_doc: Query[GetDocInput, Doc],
        list_tables: Query[ListTablesInput, TablesPage],
        get_table: Query[GetTableInput, Table],
        list_columns: Query[ListColumnsInput, ColumnsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_rows is None or get_row is None or list_docs is None or get_doc is None or list_tables is None or get_table is None or list_columns is None:
            raise ValueError("Coda connection provider and operations are required")
        if list_rows.definition().operation != LIST_ROWS_DEFINITION.operation:
            raise ValueError("Coda connection operation identity differs")
        if get_row.definition().operation != GET_ROW_DEFINITION.operation:
            raise ValueError("Coda connection operation identity differs")
        if list_docs.definition().operation != LIST_DOCS_DEFINITION.operation:
            raise ValueError("Coda connection operation identity differs")
        if get_doc.definition().operation != GET_DOC_DEFINITION.operation:
            raise ValueError("Coda connection operation identity differs")
        if list_tables.definition().operation != LIST_TABLES_DEFINITION.operation:
            raise ValueError("Coda connection operation identity differs")
        if get_table.definition().operation != GET_TABLE_DEFINITION.operation:
            raise ValueError("Coda connection operation identity differs")
        if list_columns.definition().operation != LIST_COLUMNS_DEFINITION.operation:
            raise ValueError("Coda connection operation identity differs")
        self.reference = reference
        self._list_rows = list_rows
        self._get_row = get_row
        self._list_docs = list_docs
        self._get_doc = get_doc
        self._list_tables = list_tables
        self._get_table = get_table
        self._list_columns = list_columns
        self._client = client

    def list_rows(self) -> Query[ListRowsInput, ListRowsOutput]:
        return self._list_rows

    def get_row(self) -> Query[GetRowInput, GetRowOutput]:
        return self._get_row

    def list_docs(self) -> Query[ListDocsInput, DocsPage]:
        return self._list_docs

    def get_doc(self) -> Query[GetDocInput, Doc]:
        return self._get_doc

    def list_tables(self) -> Query[ListTablesInput, TablesPage]:
        return self._list_tables

    def get_table(self) -> Query[GetTableInput, Table]:
        return self._get_table

    def list_columns(self) -> Query[ListColumnsInput, ColumnsPage]:
        return self._list_columns

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "coda.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Coda connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.coda.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Coda client is required")
    return Connection(reference, client.list_rows(), client.get_row(), client.list_docs(), client.get_doc(), client.list_tables(), client.get_table(), client.list_columns(), client)

setattr(new_connection, '__module__', 'dex_connectors.coda.connection')


def new_connection_with_operations(
    list_rows: Query[ListRowsInput, ListRowsOutput],
    get_row: Query[GetRowInput, GetRowOutput],
    list_docs: Query[ListDocsInput, DocsPage],
    get_doc: Query[GetDocInput, Doc],
    list_tables: Query[ListTablesInput, TablesPage],
    get_table: Query[GetTableInput, Table],
    list_columns: Query[ListColumnsInput, ColumnsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_rows, get_row, list_docs, get_doc, list_tables, get_table, list_columns)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.coda.connection')


class CredentialMaterialError(ValueError):
    "Stored Coda credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Coda stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Coda stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Coda credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Coda credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Coda connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Coda project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Coda project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.coda.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Coda configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Coda configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Coda configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Coda configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
