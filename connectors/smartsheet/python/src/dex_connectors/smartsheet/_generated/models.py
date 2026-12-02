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


# ListSheetsInput selects one page of accessible sheets.
@dataclass(frozen=True, slots=True)
class ListSheetsInput:
    # Page is the 1-based page number; zero selects page one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize is records per page; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListSheetsInput, '__module__', 'dex_connectors.smartsheet.models')


# SheetSummary is a sheet identity and display name.
@dataclass(frozen=True, slots=True)
class SheetSummary:
    # ID is the provider-assigned resource identity.
    id: int = 0
    # Name is the resource display name.
    name: str = ''


setattr(SheetSummary, '__module__', 'dex_connectors.smartsheet.models')


# SheetPage is one Smartsheet list page.
@dataclass(frozen=True, slots=True)
class SheetPage:
    # Sheets contains the accessible sheets on this page.
    sheets: tuple[SheetSummary, ...] = ()
    # PageNumber is the provider-returned 1-based page number.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    # TotalCount counts all accessible matching sheets.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sheets', _replace_nil_slices(self.sheets, 1))


SheetPage.__annotations__['sheets'] = tuple[SheetSummary, ...] | None
SheetPage.__dataclass_fields__['sheets'].type = tuple[SheetSummary, ...] | None
setattr(SheetPage, '__module__', 'dex_connectors.smartsheet.models')


# GetSheetInput identifies one sheet.
@dataclass(frozen=True, slots=True)
class GetSheetInput:
    # SheetID is the positive numeric Smartsheet sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})


setattr(GetSheetInput, '__module__', 'dex_connectors.smartsheet.models')


# SheetColumn is a column identity and title.
@dataclass(frozen=True, slots=True)
class SheetColumn:
    # ID is the provider-assigned resource identity.
    id: int = 0
    # Title is the column heading.
    title: str = ''


setattr(SheetColumn, '__module__', 'dex_connectors.smartsheet.models')


# SheetRow is a sheet row with its cell values.
@dataclass(frozen=True, slots=True)
class SheetRow:
    # ID is the provider-assigned resource identity.
    id: int = 0
    # Cells preserves each row cell as provider JSON.
    cells: tuple[Any, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'cells', _replace_nil_slices(self.cells, 1))


SheetRow.__annotations__['cells'] = tuple[Any, ...] | None
SheetRow.__dataclass_fields__['cells'].type = tuple[Any, ...] | None
setattr(SheetRow, '__module__', 'dex_connectors.smartsheet.models')


# Sheet contains the requested sheet's metadata, columns, and rows.
@dataclass(frozen=True, slots=True)
class Sheet:
    # ID is the provider-assigned resource identity.
    id: int = 0
    # Name is the resource display name.
    name: str = ''
    # Columns describes the sheet columns.
    columns: tuple[SheetColumn, ...] = ()
    # Rows contains the sheet rows returned by the API.
    rows: tuple[SheetRow, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'columns', _replace_nil_slices(self.columns, 1))
        object.__setattr__(self, 'rows', _replace_nil_slices(self.rows, 1))


Sheet.__annotations__['columns'] = tuple[SheetColumn, ...] | None
Sheet.__dataclass_fields__['columns'].type = tuple[SheetColumn, ...] | None
Sheet.__annotations__['rows'] = tuple[SheetRow, ...] | None
Sheet.__dataclass_fields__['rows'].type = tuple[SheetRow, ...] | None
setattr(Sheet, '__module__', 'dex_connectors.smartsheet.models')


# GetRowInput identifies a row within a sheet.
@dataclass(frozen=True, slots=True)
class GetRowInput:
    # SheetID is the positive decimal sheet ID from Sheet Actions > Properties.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # RowID is the positive decimal row ID returned by the API.
    row_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'rowId'})


setattr(GetRowInput, '__module__', 'dex_connectors.smartsheet.models')


# RowCellInput sets a text cell in a row.
@dataclass(frozen=True, slots=True)
class RowCellInput:
    # ColumnID is a column ID from getSheet.
    column_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'columnId'})
    # Value is the text value to write, at most 4000 characters.
    value: str = ''


setattr(RowCellInput, '__module__', 'dex_connectors.smartsheet.models')


# AddRowInput appends one row to a sheet.
@dataclass(frozen=True, slots=True)
class AddRowInput:
    # SheetID is the positive decimal sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # Cells are text values for distinct columns in that sheet.
    cells: tuple[RowCellInput, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'cells', _replace_nil_slices(self.cells, 1))


AddRowInput.__annotations__['cells'] = tuple[RowCellInput, ...] | None
AddRowInput.__dataclass_fields__['cells'].type = tuple[RowCellInput, ...] | None
setattr(AddRowInput, '__module__', 'dex_connectors.smartsheet.models')


# UpdateRowInput replaces text values in one row's cells.
@dataclass(frozen=True, slots=True)
class UpdateRowInput:
    # SheetID is the positive decimal sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # RowID is the positive decimal row ID.
    row_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'rowId'})
    # Cells are text values for distinct columns.
    cells: tuple[RowCellInput, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'cells', _replace_nil_slices(self.cells, 1))


UpdateRowInput.__annotations__['cells'] = tuple[RowCellInput, ...] | None
UpdateRowInput.__dataclass_fields__['cells'].type = tuple[RowCellInput, ...] | None
setattr(UpdateRowInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteRowInput identifies a row to remove.
@dataclass(frozen=True, slots=True)
class DeleteRowInput:
    # SheetID is the positive decimal sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # RowID is the positive decimal row ID.
    row_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'rowId'})


setattr(DeleteRowInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteRowOutput confirms the removed row ID.
@dataclass(frozen=True, slots=True)
class DeleteRowOutput:
    # RowID is the removed row ID.
    row_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'rowId'})


setattr(DeleteRowOutput, '__module__', 'dex_connectors.smartsheet.models')


# CreateSheetInWorkspaceInput creates a sheet at a workspace's top level.
@dataclass(frozen=True, slots=True)
class CreateSheetInWorkspaceInput:
    # WorkspaceID is the positive decimal workspace ID from Smartsheet Home.
    workspace_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'workspaceId'})
    # Name is the new sheet's display name.
    name: str = ''
    # PrimaryColumnTitle is the title of its required text primary column.
    primary_column_title: str = _dataclass_field(default='', metadata={'dex_json_name': 'primaryColumnTitle'})


setattr(CreateSheetInWorkspaceInput, '__module__', 'dex_connectors.smartsheet.models')


# CreateSheetInFolderInput creates a sheet within a folder.
@dataclass(frozen=True, slots=True)
class CreateSheetInFolderInput:
    # FolderID is the positive decimal folder ID from Smartsheet Home.
    folder_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'folderId'})
    # Name is the new sheet's display name.
    name: str = ''
    # PrimaryColumnTitle is the title of its required text primary column.
    primary_column_title: str = _dataclass_field(default='', metadata={'dex_json_name': 'primaryColumnTitle'})


setattr(CreateSheetInFolderInput, '__module__', 'dex_connectors.smartsheet.models')


# UpdateSheetInput replaces a sheet's name.
@dataclass(frozen=True, slots=True)
class UpdateSheetInput:
    # SheetID is the positive decimal sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # Name is the replacement display name.
    name: str = ''


setattr(UpdateSheetInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteSheetInput identifies a sheet to remove.
@dataclass(frozen=True, slots=True)
class DeleteSheetInput:
    # SheetID is the positive decimal sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})


setattr(DeleteSheetInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteSheetOutput confirms the removed sheet ID.
@dataclass(frozen=True, slots=True)
class DeleteSheetOutput:
    # SheetID is the removed sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})


setattr(DeleteSheetOutput, '__module__', 'dex_connectors.smartsheet.models')


# ListColumnsInput selects one page of a sheet's columns.
@dataclass(frozen=True, slots=True)
class ListColumnsInput:
    # SheetID is the positive sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # Page is 1-based; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListColumnsInput, '__module__', 'dex_connectors.smartsheet.models')


# ColumnSummary identifies a column and its provider type.
@dataclass(frozen=True, slots=True)
class ColumnSummary:
    # ID is the provider-assigned column ID.
    id: int = 0
    # Title is the column display name.
    title: str = ''
    # Type is the Smartsheet column type.
    type: str = ''


setattr(ColumnSummary, '__module__', 'dex_connectors.smartsheet.models')


# ColumnPage is one page of columns.
@dataclass(frozen=True, slots=True)
class ColumnPage:
    # Columns holds the returned column definitions.
    columns: tuple[ColumnSummary, ...] = ()
    # PageNumber is the returned 1-based page number.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    # TotalCount is the number of columns in the sheet.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'columns', _replace_nil_slices(self.columns, 1))


ColumnPage.__annotations__['columns'] = tuple[ColumnSummary, ...] | None
ColumnPage.__dataclass_fields__['columns'].type = tuple[ColumnSummary, ...] | None
setattr(ColumnPage, '__module__', 'dex_connectors.smartsheet.models')


# GetColumnInput identifies one column.
@dataclass(frozen=True, slots=True)
class GetColumnInput:
    # SheetID is the positive sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # ColumnID is the positive column ID.
    column_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'columnId'})


setattr(GetColumnInput, '__module__', 'dex_connectors.smartsheet.models')


# AddColumnInput adds a text/number column to a sheet.
@dataclass(frozen=True, slots=True)
class AddColumnInput:
    # SheetID is the positive sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # Title is the new column title, at most 50 characters.
    title: str = ''
    # Index is the 0-based insertion position; zero inserts first.
    index: int = 0


setattr(AddColumnInput, '__module__', 'dex_connectors.smartsheet.models')


# UpdateColumnInput renames a column.
@dataclass(frozen=True, slots=True)
class UpdateColumnInput:
    # SheetID is the positive sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # ColumnID is the positive column ID.
    column_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'columnId'})
    # Title is the replacement title.
    title: str = ''


setattr(UpdateColumnInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteColumnInput identifies a column to remove.
@dataclass(frozen=True, slots=True)
class DeleteColumnInput:
    # SheetID is the positive sheet ID.
    sheet_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sheetId'})
    # ColumnID is the positive column ID.
    column_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'columnId'})


setattr(DeleteColumnInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteColumnOutput confirms the deleted column ID.
@dataclass(frozen=True, slots=True)
class DeleteColumnOutput:
    # ColumnID is the deleted column ID.
    column_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'columnId'})


setattr(DeleteColumnOutput, '__module__', 'dex_connectors.smartsheet.models')


# GetFolderInput identifies a folder.
@dataclass(frozen=True, slots=True)
class GetFolderInput:
    # FolderID is the positive folder ID.
    folder_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'folderId'})


setattr(GetFolderInput, '__module__', 'dex_connectors.smartsheet.models')


# FolderSummary identifies a Smartsheet folder.
@dataclass(frozen=True, slots=True)
class FolderSummary:
    # ID is the provider-assigned folder ID.
    id: int = 0
    # Name is the folder display name.
    name: str = ''


setattr(FolderSummary, '__module__', 'dex_connectors.smartsheet.models')


# CreateFolderInWorkspaceInput creates a folder in a workspace.
@dataclass(frozen=True, slots=True)
class CreateFolderInWorkspaceInput:
    # WorkspaceID is the positive parent workspace ID.
    workspace_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'workspaceId'})
    # Name is the new folder name, at most 50 characters.
    name: str = ''


setattr(CreateFolderInWorkspaceInput, '__module__', 'dex_connectors.smartsheet.models')


# CreateFolderInFolderInput creates a nested folder.
@dataclass(frozen=True, slots=True)
class CreateFolderInFolderInput:
    # FolderID is the positive parent folder ID.
    folder_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'folderId'})
    # Name is the new folder name, at most 50 characters.
    name: str = ''


setattr(CreateFolderInFolderInput, '__module__', 'dex_connectors.smartsheet.models')


# UpdateFolderInput renames a folder.
@dataclass(frozen=True, slots=True)
class UpdateFolderInput:
    # FolderID is the positive folder ID.
    folder_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'folderId'})
    # Name is the replacement name, at most 50 characters.
    name: str = ''


setattr(UpdateFolderInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteFolderInput identifies a folder to remove.
@dataclass(frozen=True, slots=True)
class DeleteFolderInput:
    # FolderID is the positive folder ID.
    folder_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'folderId'})


setattr(DeleteFolderInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteFolderOutput confirms the deleted folder ID.
@dataclass(frozen=True, slots=True)
class DeleteFolderOutput:
    # FolderID is the deleted folder ID.
    folder_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'folderId'})


setattr(DeleteFolderOutput, '__module__', 'dex_connectors.smartsheet.models')


# ListWorkspacesInput selects a workspace page.
@dataclass(frozen=True, slots=True)
class ListWorkspacesInput:
    # MaxItems is the page size, from 100 to 1000; zero uses 100.
    max_items: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxItems', 'dex_json_omit_default': True})
    # LastKey is the opaque token returned by the preceding page.
    last_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastKey', 'dex_json_omit_default': True})


setattr(ListWorkspacesInput, '__module__', 'dex_connectors.smartsheet.models')


# WorkspaceSummary identifies a Smartsheet workspace.
@dataclass(frozen=True, slots=True)
class WorkspaceSummary:
    # ID is the provider-assigned workspace ID.
    id: int = 0
    # Name is the workspace display name.
    name: str = ''


setattr(WorkspaceSummary, '__module__', 'dex_connectors.smartsheet.models')


# WorkspacePage is one token-paginated workspace result.
@dataclass(frozen=True, slots=True)
class WorkspacePage:
    # Workspaces holds accessible workspace identities.
    workspaces: tuple[WorkspaceSummary, ...] = ()
    # LastKey is the token for the next page; blank means there is no next page.
    last_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastKey'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'workspaces', _replace_nil_slices(self.workspaces, 1))


WorkspacePage.__annotations__['workspaces'] = tuple[WorkspaceSummary, ...] | None
WorkspacePage.__dataclass_fields__['workspaces'].type = tuple[WorkspaceSummary, ...] | None
setattr(WorkspacePage, '__module__', 'dex_connectors.smartsheet.models')


# GetWorkspaceInput identifies a workspace.
@dataclass(frozen=True, slots=True)
class GetWorkspaceInput:
    # WorkspaceID is the positive workspace ID.
    workspace_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'workspaceId'})


setattr(GetWorkspaceInput, '__module__', 'dex_connectors.smartsheet.models')


# CreateWorkspaceInput creates a workspace.
@dataclass(frozen=True, slots=True)
class CreateWorkspaceInput:
    # Name is the workspace display name, at most 255 characters.
    name: str = ''


setattr(CreateWorkspaceInput, '__module__', 'dex_connectors.smartsheet.models')


# UpdateWorkspaceInput renames a workspace.
@dataclass(frozen=True, slots=True)
class UpdateWorkspaceInput:
    # WorkspaceID is the positive workspace ID.
    workspace_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'workspaceId'})
    # Name is the replacement workspace name.
    name: str = ''


setattr(UpdateWorkspaceInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteWorkspaceInput identifies a workspace to remove.
@dataclass(frozen=True, slots=True)
class DeleteWorkspaceInput:
    # WorkspaceID is the positive workspace ID.
    workspace_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'workspaceId'})


setattr(DeleteWorkspaceInput, '__module__', 'dex_connectors.smartsheet.models')


# DeleteWorkspaceOutput confirms the deleted workspace ID.
@dataclass(frozen=True, slots=True)
class DeleteWorkspaceOutput:
    # WorkspaceID is the deleted workspace ID.
    workspace_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'workspaceId'})


setattr(DeleteWorkspaceOutput, '__module__', 'dex_connectors.smartsheet.models')
