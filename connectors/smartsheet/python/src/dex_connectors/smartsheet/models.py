# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import AddColumnInput as AddColumnInput
from ._generated.models import AddRowInput as AddRowInput
from ._generated.models import ColumnPage as ColumnPage
from ._generated.models import ColumnSummary as ColumnSummary
from ._generated.models import CreateFolderInFolderInput as CreateFolderInFolderInput
from ._generated.models import CreateFolderInWorkspaceInput as CreateFolderInWorkspaceInput
from ._generated.models import CreateSheetInFolderInput as CreateSheetInFolderInput
from ._generated.models import CreateSheetInWorkspaceInput as CreateSheetInWorkspaceInput
from ._generated.models import CreateWorkspaceInput as CreateWorkspaceInput
from ._generated.models import DeleteColumnInput as DeleteColumnInput
from ._generated.models import DeleteColumnOutput as DeleteColumnOutput
from ._generated.models import DeleteFolderInput as DeleteFolderInput
from ._generated.models import DeleteFolderOutput as DeleteFolderOutput
from ._generated.models import DeleteRowInput as DeleteRowInput
from ._generated.models import DeleteRowOutput as DeleteRowOutput
from ._generated.models import DeleteSheetInput as DeleteSheetInput
from ._generated.models import DeleteSheetOutput as DeleteSheetOutput
from ._generated.models import DeleteWorkspaceInput as DeleteWorkspaceInput
from ._generated.models import DeleteWorkspaceOutput as DeleteWorkspaceOutput
from ._generated.models import FolderSummary as FolderSummary
from ._generated.models import GetColumnInput as GetColumnInput
from ._generated.models import GetFolderInput as GetFolderInput
from ._generated.models import GetRowInput as GetRowInput
from ._generated.models import (
    GetSheetInput as GetSheetInput,
)
from ._generated.models import GetWorkspaceInput as GetWorkspaceInput
from ._generated.models import ListColumnsInput as ListColumnsInput
from ._generated.models import (
    ListSheetsInput as ListSheetsInput,
)
from ._generated.models import ListWorkspacesInput as ListWorkspacesInput
from ._generated.models import RowCellInput as RowCellInput
from ._generated.models import Sheet as Sheet
from ._generated.models import (
    SheetColumn as SheetColumn,
)
from ._generated.models import SheetPage as SheetPage
from ._generated.models import SheetRow as SheetRow
from ._generated.models import (
    SheetSummary as SheetSummary,
)
from ._generated.models import UpdateColumnInput as UpdateColumnInput
from ._generated.models import UpdateFolderInput as UpdateFolderInput
from ._generated.models import UpdateRowInput as UpdateRowInput
from ._generated.models import UpdateSheetInput as UpdateSheetInput
from ._generated.models import UpdateWorkspaceInput as UpdateWorkspaceInput
from ._generated.models import WorkspacePage as WorkspacePage
from ._generated.models import WorkspaceSummary as WorkspaceSummary

SheetPage.__doc__ = "One page of sheets with Smartsheet's page number and total count."
SheetRow.__doc__ = "Row identity and its provider cell objects as untouched JSON."
Sheet.__doc__ = "Sheet with its columns and rows."

ListSheetsInput.__doc__ = "Page of sheets; page zero means 1 and page_size zero means 100, at most 1000."
SheetSummary.__doc__ = "Sheet identity and name from a sheet page."
GetSheetInput.__doc__ = "Positive Smartsheet sheet ID."
SheetColumn.__doc__ = "Column identity and title."