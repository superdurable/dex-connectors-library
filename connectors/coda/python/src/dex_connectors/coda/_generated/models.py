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


# ListRowsInput selects a Coda table page.
@dataclass(frozen=True, slots=True)
class ListRowsInput:
    # DocID is the ID from the document URL.
    doc_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'docId'})
    # TableID is the stable table ID, such as grid-abc.
    table_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableId'})
    # Limit caps rows at 500; zero uses Coda's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageToken is the opaque nextPageToken from a prior page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListRowsInput, '__module__', 'dex_connectors.coda.models')


# ListRowsOutput preserves the Coda row page.
@dataclass(frozen=True, slots=True)
class ListRowsOutput:
    # Data contains items and a possible nextPageToken.
    data: Any = None


setattr(ListRowsOutput, '__module__', 'dex_connectors.coda.models')


# GetRowInput selects one Coda row.
@dataclass(frozen=True, slots=True)
class GetRowInput:
    # DocID is the document ID.
    doc_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'docId'})
    # TableID is the stable table ID.
    table_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableId'})
    # RowID is the stable row ID, such as i-abc.
    row_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'rowId'})


setattr(GetRowInput, '__module__', 'dex_connectors.coda.models')


# GetRowOutput preserves one Coda row.
@dataclass(frozen=True, slots=True)
class GetRowOutput:
    # Data is the row JSON object.
    data: Any = None


setattr(GetRowOutput, '__module__', 'dex_connectors.coda.models')


# ListDocsInput selects one page of accessible documents.
@dataclass(frozen=True, slots=True)
class ListDocsInput:
    # Limit caps returned docs at 500; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageToken is the opaque token from a prior page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListDocsInput, '__module__', 'dex_connectors.coda.models')


# Doc identifies one Coda document.
@dataclass(frozen=True, slots=True)
class Doc:
    # ID is the stable document identifier.
    id: str = ''
    # Name is the document's display name.
    name: str = ''


setattr(Doc, '__module__', 'dex_connectors.coda.models')


# DocsPage contains one bounded doc page.
@dataclass(frozen=True, slots=True)
class DocsPage:
    # Items are the returned docs.
    items: tuple[Doc, ...] = ()
    # NextPageToken requests the following page; blank means no more pages.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


DocsPage.__annotations__['items'] = tuple[Doc, ...] | None
DocsPage.__dataclass_fields__['items'].type = tuple[Doc, ...] | None
setattr(DocsPage, '__module__', 'dex_connectors.coda.models')


# GetDocInput identifies one accessible document.
@dataclass(frozen=True, slots=True)
class GetDocInput:
    # DocID is the document identifier from its URL.
    doc_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'docId'})


setattr(GetDocInput, '__module__', 'dex_connectors.coda.models')


# ListTablesInput selects one table page within a doc.
@dataclass(frozen=True, slots=True)
class ListTablesInput:
    # DocID identifies the parent doc.
    doc_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'docId'})
    # Limit caps returned tables at 500; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageToken is the opaque token from a prior page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListTablesInput, '__module__', 'dex_connectors.coda.models')


# Table identifies a Coda table or view.
@dataclass(frozen=True, slots=True)
class Table:
    # ID is the stable table identifier.
    id: str = ''
    # Name is the table's display name.
    name: str = ''


setattr(Table, '__module__', 'dex_connectors.coda.models')


# TablesPage contains one bounded table page.
@dataclass(frozen=True, slots=True)
class TablesPage:
    # Items are the returned tables and views.
    items: tuple[Table, ...] = ()
    # NextPageToken requests the following page; blank means no more pages.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


TablesPage.__annotations__['items'] = tuple[Table, ...] | None
TablesPage.__dataclass_fields__['items'].type = tuple[Table, ...] | None
setattr(TablesPage, '__module__', 'dex_connectors.coda.models')


# GetTableInput identifies one table or view.
@dataclass(frozen=True, slots=True)
class GetTableInput:
    # DocID identifies the parent doc.
    doc_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'docId'})
    # TableID identifies the table or view.
    table_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableId'})


setattr(GetTableInput, '__module__', 'dex_connectors.coda.models')


# ListColumnsInput selects one column page within a table.
@dataclass(frozen=True, slots=True)
class ListColumnsInput:
    # DocID identifies the parent doc.
    doc_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'docId'})
    # TableID identifies the parent table.
    table_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableId'})
    # Limit caps returned columns at 500; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageToken is the opaque token from a prior page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListColumnsInput, '__module__', 'dex_connectors.coda.models')


# Column identifies a Coda table column.
@dataclass(frozen=True, slots=True)
class Column:
    # ID is the stable column identifier.
    id: str = ''
    # Name is the column's display name.
    name: str = ''


setattr(Column, '__module__', 'dex_connectors.coda.models')


# ColumnsPage contains one bounded column page.
@dataclass(frozen=True, slots=True)
class ColumnsPage:
    # Items are the returned columns.
    items: tuple[Column, ...] = ()
    # NextPageToken requests the following page; blank means no more pages.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


ColumnsPage.__annotations__['items'] = tuple[Column, ...] | None
ColumnsPage.__dataclass_fields__['items'].type = tuple[Column, ...] | None
setattr(ColumnsPage, '__module__', 'dex_connectors.coda.models')
