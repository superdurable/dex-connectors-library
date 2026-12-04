# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Column, ColumnsPage, DatabasesPage, ListColumnsInput, ListDatabasesInput, ListTablesInput, TablesPage
from .definitions import CONNECTOR_ID, DEFECT, INVALID_RESPONSE, LISTED, LIST_COLUMNS_DEFINITION, LIST_DATABASES_DEFINITION, LIST_TABLES_DEFINITION, PROVIDER_REJECTED

def list_databases_listed(value: DatabasesPage, failure: Failure | None = None) -> Case[DatabasesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_databases_listed, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_databases_provider_rejected(value: DatabasesPage, failure: Failure | None = None) -> Case[DatabasesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_databases_provider_rejected, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_databases_invalid_response(value: DatabasesPage, failure: Failure | None = None) -> Case[DatabasesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_databases_invalid_response, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_databases_defect(value: DatabasesPage, failure: Failure | None = None) -> Case[DatabasesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_databases_defect, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_databases_retry(failure: Failure, after_seconds: float = 0) -> Case[DatabasesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_databases_retry, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_databases_listed_default() -> Case[DatabasesPage]:
    return Case.branch_result(LISTED, DatabasesPage(names=('analytics', 'default'), has_more=False))

setattr(list_databases_listed_default, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_tables_listed(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tables_listed, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_tables_provider_rejected(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tables_provider_rejected, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_tables_invalid_response(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tables_invalid_response, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_tables_defect(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tables_defect, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_tables_retry(failure: Failure, after_seconds: float = 0) -> Case[TablesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tables_retry, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_tables_listed_default() -> Case[TablesPage]:
    return Case.branch_result(LISTED, TablesPage(database='analytics', names=('events', 'users'), has_more=False))

setattr(list_tables_listed_default, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_columns_listed(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_columns_listed, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_columns_provider_rejected(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_columns_provider_rejected, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_columns_invalid_response(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_columns_invalid_response, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_columns_defect(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_columns_defect, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_columns_retry(failure: Failure, after_seconds: float = 0) -> Case[ColumnsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_columns_retry, '__module__', "dex_connectors.clickhouse.clickhousemock")

def list_columns_listed_default() -> Case[ColumnsPage]:
    return Case.branch_result(LISTED, ColumnsPage(database='analytics', table='events', columns=(Column(name='id', type='UInt64'), Column(name='event', type='String')), has_more=False))

setattr(list_columns_listed_default, '__module__', "dex_connectors.clickhouse.clickhousemock")


class Mock:

    def __init__(self, connection_name: str = "clickhouse") -> None:
        self.list_databases_script: Query[ListDatabasesInput, DatabasesPage] = Query(LIST_DATABASES_DEFINITION)
        self.list_databases_script.default(list_databases_listed_default())
        self.list_tables_script: Query[ListTablesInput, TablesPage] = Query(LIST_TABLES_DEFINITION)
        self.list_tables_script.default(list_tables_listed_default())
        self.list_columns_script: Query[ListColumnsInput, ColumnsPage] = Query(LIST_COLUMNS_DEFINITION)
        self.list_columns_script.default(list_columns_listed_default())
        self._connection = new_connection_with_operations(
            list_databases=self.list_databases_script,
            list_tables=self.list_tables_script,
            list_columns=self.list_columns_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.clickhouse.clickhousemock")

__all__ = [
    "Mock",
    "list_databases_listed",
    "list_databases_provider_rejected",
    "list_databases_invalid_response",
    "list_databases_defect",
    "list_databases_retry",
    "list_databases_listed_default",
    "list_tables_listed",
    "list_tables_provider_rejected",
    "list_tables_invalid_response",
    "list_tables_defect",
    "list_tables_retry",
    "list_tables_listed_default",
    "list_columns_listed",
    "list_columns_provider_rejected",
    "list_columns_invalid_response",
    "list_columns_defect",
    "list_columns_retry",
    "list_columns_listed_default",
]
