# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import ColumnPage as ColumnPage
from ._generated.models import ColumnSummary as ColumnSummary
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
from ._generated.models import Sheet as Sheet
from ._generated.models import (
    SheetColumn as SheetColumn,
)
from ._generated.models import SheetPage as SheetPage
from ._generated.models import SheetRow as SheetRow
from ._generated.models import (
    SheetSummary as SheetSummary,
)
from ._generated.models import WorkspacePage as WorkspacePage
from ._generated.models import WorkspaceSummary as WorkspaceSummary

SheetPage.__doc__ = "One page of sheets with Smartsheet's page number and total count."
SheetRow.__doc__ = "Row identity and its provider cell objects as untouched JSON."
Sheet.__doc__ = "Sheet with its columns and rows."

ListSheetsInput.__doc__ = "Page of sheets; page zero means 1 and page_size zero means 100, at most 1000."
SheetSummary.__doc__ = "Sheet identity and name from a sheet page."
GetSheetInput.__doc__ = "Positive Smartsheet sheet ID."
SheetColumn.__doc__ = "Column identity and title."