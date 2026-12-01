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


# UpsertRowsInput replaces rows on a database-enforced unique conflict key.
@dataclass(frozen=True, slots=True)
class UpsertRowsInput:
    # Table is an exposed table name.
    table: str = ''
    # OnConflict is a comma-separated list of unique columns; the database must enforce uniqueness.
    on_conflict: str = _dataclass_field(default='', metadata={'dex_json_name': 'onConflict'})
    # Rows contain complete replacement values for all fields the caller owns.
    rows: tuple[dict[str, Any] | None, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rows', _replace_nil_slices(self.rows, 1))


UpsertRowsInput.__annotations__['rows'] = tuple[dict[str, Any] | None, ...] | None
UpsertRowsInput.__dataclass_fields__['rows'].type = tuple[dict[str, Any] | None, ...] | None
setattr(UpsertRowsInput, '__module__', 'dex_connectors.supabase.models')


# UpsertRowsOutput preserves returned PostgREST rows.
@dataclass(frozen=True, slots=True)
class UpsertRowsOutput:
    # Data is the JSON row array returned after the merge.
    data: Any = None


setattr(UpsertRowsOutput, '__module__', 'dex_connectors.supabase.models')


# SelectRowsInput reads a bounded PostgREST table page.
@dataclass(frozen=True, slots=True)
class SelectRowsInput:
    # Table is an exposed table name.
    table: str = ''
    # Columns is a comma-separated PostgREST select expression; blank selects all columns.
    columns: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps rows, from 1 through 1000; zero selects 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset skips this many rows.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SelectRowsInput, '__module__', 'dex_connectors.supabase.models')


# SelectRowsOutput preserves the selected JSON row array.
@dataclass(frozen=True, slots=True)
class SelectRowsOutput:
    # Data is the JSON array of selected rows.
    data: Any = None


setattr(SelectRowsOutput, '__module__', 'dex_connectors.supabase.models')


# GetRowInput identifies one row by a column equality filter.
@dataclass(frozen=True, slots=True)
class GetRowInput:
    # Table is an exposed table name.
    table: str = ''
    # Column is the column used to identify the row.
    column: str = ''
    # Value is the nonempty equality value.
    value: str = ''


setattr(GetRowInput, '__module__', 'dex_connectors.supabase.models')


# GetRowOutput holds the selected row.
@dataclass(frozen=True, slots=True)
class GetRowOutput:
    # Data is the selected JSON object.
    data: Any = None


setattr(GetRowOutput, '__module__', 'dex_connectors.supabase.models')


# UpdateRowInput replaces named columns on rows matching the equality filter.
@dataclass(frozen=True, slots=True)
class UpdateRowInput:
    # Table is an exposed table name.
    table: str = ''
    # Column is the equality filter column.
    column: str = ''
    # Value is the nonempty equality value.
    value: str = ''
    # Values are literal replacement column values; expressions are not evaluated.
    values: dict[str, Any] | None = None


setattr(UpdateRowInput, '__module__', 'dex_connectors.supabase.models')


# UpdateRowOutput holds the rows returned after replacement.
@dataclass(frozen=True, slots=True)
class UpdateRowOutput:
    # Data is the JSON row array.
    data: Any = None


setattr(UpdateRowOutput, '__module__', 'dex_connectors.supabase.models')


# DeleteRowInput identifies rows to delete by a required equality filter.
@dataclass(frozen=True, slots=True)
class DeleteRowInput:
    # Table is an exposed table name.
    table: str = ''
    # Column is the equality filter column.
    column: str = ''
    # Value is the nonempty equality value.
    value: str = ''


setattr(DeleteRowInput, '__module__', 'dex_connectors.supabase.models')


# DeleteRowOutput holds deleted rows returned by PostgREST.
@dataclass(frozen=True, slots=True)
class DeleteRowOutput:
    # Data is the JSON row array, empty if no row matched.
    data: Any = None


setattr(DeleteRowOutput, '__module__', 'dex_connectors.supabase.models')


# CreateRowInput inserts one row with a database-enforced unique string key.
@dataclass(frozen=True, slots=True)
class CreateRowInput:
    # Table is an exposed table name.
    table: str = ''
    # UniqueColumn has a database-enforced unique constraint and is present in Values.
    unique_column: str = _dataclass_field(default='', metadata={'dex_json_name': 'uniqueColumn'})
    # UniqueValue is this request's unique marker, distinct from other inserts.
    unique_value: str = _dataclass_field(default='', metadata={'dex_json_name': 'uniqueValue'})
    # Values are the columns to insert, including UniqueColumn and UniqueValue.
    values: dict[str, Any] | None = None


setattr(CreateRowInput, '__module__', 'dex_connectors.supabase.models')


# CreateRowOutput holds the inserted or reconciled row.
@dataclass(frozen=True, slots=True)
class CreateRowOutput:
    # Data is the JSON row object.
    data: Any = None


setattr(CreateRowOutput, '__module__', 'dex_connectors.supabase.models')
