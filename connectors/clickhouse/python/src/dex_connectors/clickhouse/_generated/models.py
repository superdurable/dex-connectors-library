# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListDatabasesInput requests the first bounded metadata page.
@dataclass(frozen=True, slots=True)
class ListDatabasesInput:
    pass


setattr(ListDatabasesInput, '__module__', 'dex_connectors.clickhouse.models')


# DatabasesPage contains at most 100 sorted database names.
@dataclass(frozen=True, slots=True)
class DatabasesPage:
    # Names contains the first 100 database names.
    names: tuple[str, ...] = ()
    # HasMore indicates that another database exists after this page.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'names', _replace_nil_slices(self.names, 1))


DatabasesPage.__annotations__['names'] = tuple[str, ...] | None
DatabasesPage.__dataclass_fields__['names'].type = tuple[str, ...] | None
setattr(DatabasesPage, '__module__', 'dex_connectors.clickhouse.models')


# ListTablesInput selects the non-secret ClickHouse database to inspect.
@dataclass(frozen=True, slots=True)
class ListTablesInput:
    # Database is the exact database name shown by SHOW DATABASES.
    database: str = ''


setattr(ListTablesInput, '__module__', 'dex_connectors.clickhouse.models')


# TablesPage contains at most 100 sorted table names.
@dataclass(frozen=True, slots=True)
class TablesPage:
    # Database is the database that was inspected.
    database: str = ''
    # Names contains the first 100 table names in sorted order.
    names: tuple[str, ...] = ()
    # HasMore reports whether another table was present after the first 100.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'names', _replace_nil_slices(self.names, 1))


TablesPage.__annotations__['names'] = tuple[str, ...] | None
TablesPage.__dataclass_fields__['names'].type = tuple[str, ...] | None
setattr(TablesPage, '__module__', 'dex_connectors.clickhouse.models')


# ListColumnsInput identifies one ClickHouse table without exposing SQL.
@dataclass(frozen=True, slots=True)
class ListColumnsInput:
    # Database is the exact database name shown by SHOW DATABASES.
    database: str = ''
    # Table is the exact table name shown by SHOW TABLES.
    table: str = ''


setattr(ListColumnsInput, '__module__', 'dex_connectors.clickhouse.models')


# Column describes one table column.
@dataclass(frozen=True, slots=True)
class Column:
    # Name is the provider column name.
    name: str = ''
    # Type is the provider column type expression.
    type: str = ''


setattr(Column, '__module__', 'dex_connectors.clickhouse.models')


# ColumnsPage contains at most 100 columns in table position order.
@dataclass(frozen=True, slots=True)
class ColumnsPage:
    # Database is the inspected database.
    database: str = ''
    # Table is the inspected table.
    table: str = ''
    # Columns are the first 100 column definitions.
    columns: tuple[Column, ...] = ()
    # HasMore indicates that another column exists after this page.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'columns', _replace_nil_slices(self.columns, 1))


ColumnsPage.__annotations__['columns'] = tuple[Column, ...] | None
ColumnsPage.__dataclass_fields__['columns'].type = tuple[Column, ...] | None
setattr(ColumnsPage, '__module__', 'dex_connectors.clickhouse.models')
