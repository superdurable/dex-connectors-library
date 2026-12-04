# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Coda client and mock bindings for a named Dex connection."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from ._generated import connection as generated
from ._generated import definitions
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import GET_ROW_DEFINITION as GET_ROW_DEFINITION
from .client import LIST_ROWS_DEFINITION as LIST_ROWS_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import (
    ColumnsPage,
    Doc,
    DocsPage,
    GetDocInput,
    GetTableInput,
    ListColumnsInput,
    ListDocsInput,
    ListTablesInput,
    Table,
    TablesPage,
)
from .models import GetRowInput as GetRowInput
from .models import GetRowOutput as GetRowOutput
from .models import ListRowsInput as ListRowsInput
from .models import ListRowsOutput as ListRowsOutput


class Connection:
    """Bind row and metadata queries outside Flow state."""

    __slots__ = (
        "reference",
        "_client",
        "_list_rows",
        "_get_row",
        "_list_docs",
        "_get_doc",
        "_list_tables",
        "_get_table",
        "_list_columns",
    )

    def __init__(
        self,
        reference: ConnectionRef,
        list_rows: Query[ListRowsInput, ListRowsOutput],
        get_row: Query[GetRowInput, GetRowOutput],
        client: Client | None = None,
        *,
        list_docs: Query[ListDocsInput, DocsPage] | None = None,
        get_doc: Query[GetDocInput, Doc] | None = None,
        list_tables: Query[ListTablesInput, TablesPage] | None = None,
        get_table: Query[GetTableInput, Table] | None = None,
        list_columns: Query[ListColumnsInput, ColumnsPage] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_rows is None or get_row is None:
            raise ValueError("Coda connection provider and row queries are required")
        for query, expected in (
            (list_rows, definitions.LIST_ROWS_DEFINITION),
            (get_row, definitions.GET_ROW_DEFINITION),
            (list_docs, definitions.LIST_DOCS_DEFINITION),
            (get_doc, definitions.GET_DOC_DEFINITION),
            (list_tables, definitions.LIST_TABLES_DEFINITION),
            (get_table, definitions.GET_TABLE_DEFINITION),
            (list_columns, definitions.LIST_COLUMNS_DEFINITION),
        ):
            if query is not None and query.definition().operation != expected.operation:
                raise ValueError("Coda connection operation identity differs")
        self._list_rows = list_rows
        self._get_row = get_row
        self._list_docs = list_docs
        self._get_doc = get_doc
        self._list_tables = list_tables
        self._get_table = get_table
        self._list_columns = list_columns
        self._client = client
        self.reference = reference

    def list_rows(self) -> Query[ListRowsInput, ListRowsOutput]:
        """Return the bound listRows query."""
        return self._list_rows

    def get_row(self) -> Query[GetRowInput, GetRowOutput]:
        """Return the bound getRow query."""
        return self._get_row

    def list_docs(self) -> Query[ListDocsInput, DocsPage]:
        """Return the bound listDocs query."""
        if self._list_docs is None:
            raise ValueError("Supply list_docs to bind this Step")
        return self._list_docs

    def get_doc(self) -> Query[GetDocInput, Doc]:
        """Return the bound getDoc query."""
        if self._get_doc is None:
            raise ValueError("Supply get_doc to bind this Step")
        return self._get_doc

    def list_tables(self) -> Query[ListTablesInput, TablesPage]:
        """Return the bound listTables query."""
        if self._list_tables is None:
            raise ValueError("Supply list_tables to bind this Step")
        return self._list_tables

    def get_table(self) -> Query[GetTableInput, Table]:
        """Return the bound getTable query."""
        if self._get_table is None:
            raise ValueError("Supply get_table to bind this Step")
        return self._get_table

    def list_columns(self) -> Query[ListColumnsInput, ColumnsPage]:
        """Return the bound listColumns query."""
        if self._list_columns is None:
            raise ValueError("Supply list_columns to bind this Step")
        return self._list_columns

    async def aclose(self) -> None:
        """Release the bound client's transport."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "coda.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Coda connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind the client queries and close their transport with the connection."""
    if client is None:
        raise ValueError("Coda client is required")
    return Connection(
        reference,
        client.list_rows(),
        client.get_row(),
        client,
        list_docs=client.list_docs(),
        get_doc=client.get_doc(),
        list_tables=client.list_tables(),
        get_table=client.get_table(),
        list_columns=client.list_columns(),
    )


def new_connection_with_operations(
    list_rows: Query[ListRowsInput, ListRowsOutput],
    get_row: Query[GetRowInput, GetRowOutput],
    reference: ConnectionRef,
    *,
    list_docs: Query[ListDocsInput, DocsPage] | None = None,
    get_doc: Query[GetDocInput, Doc] | None = None,
    list_tables: Query[ListTablesInput, TablesPage] | None = None,
    get_table: Query[GetTableInput, Table] | None = None,
    list_columns: Query[ListColumnsInput, ColumnsPage] | None = None,
) -> Connection:
    """Bind the supplied operations to a Coda connection."""
    return Connection(
        reference,
        list_rows,
        get_row,
        list_docs=list_docs,
        get_doc=get_doc,
        list_tables=list_tables,
        get_table=get_table,
        list_columns=list_columns,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load settings and resolve project credentials on each read."""
    bound = generated.new_project_connection(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.list_rows(),
        bound.get_row(),
        bound._client,
        list_docs=bound.list_docs(),
        get_doc=bound.get_doc(),
        list_tables=bound.list_tables(),
        get_table=bound.get_table(),
        list_columns=bound.list_columns(),
    )
