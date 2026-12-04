# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public operation-specific Step factories from connector.yaml."""

from collections.abc import Callable as Callable
from collections.abc import Mapping as Mapping
from typing import TypeVar as TypeVar

import dex as dex
from dex_connectors.sdk import QueryResult as QueryResult
from dex_connectors.sdk import QueryStep as QueryStep
from dex_connectors.sdk import QueryStepConfig as QueryStepConfig
from dex_connectors.sdk import StepAnnotations as StepAnnotations

from ._generated.steps import (
    StepInput as StepInput,
)
from ._generated.steps import new_add_column_step as new_add_column_step
from ._generated.steps import new_add_row_step as new_add_row_step
from ._generated.steps import new_create_folder_in_folder_step as new_create_folder_in_folder_step
from ._generated.steps import new_create_folder_in_workspace_step as new_create_folder_in_workspace_step
from ._generated.steps import new_create_sheet_in_folder_step as new_create_sheet_in_folder_step
from ._generated.steps import new_create_sheet_in_workspace_step as new_create_sheet_in_workspace_step
from ._generated.steps import new_create_workspace_step as new_create_workspace_step
from ._generated.steps import new_delete_column_step as new_delete_column_step
from ._generated.steps import new_delete_folder_step as new_delete_folder_step
from ._generated.steps import new_delete_row_step as new_delete_row_step
from ._generated.steps import new_delete_sheet_step as new_delete_sheet_step
from ._generated.steps import new_delete_workspace_step as new_delete_workspace_step
from ._generated.steps import new_get_column_step as new_get_column_step
from ._generated.steps import new_get_folder_step as new_get_folder_step
from ._generated.steps import new_get_row_step as new_get_row_step
from ._generated.steps import (
    new_get_sheet_step as new_get_sheet_step,
)
from ._generated.steps import new_get_workspace_step as new_get_workspace_step
from ._generated.steps import new_list_columns_step as new_list_columns_step
from ._generated.steps import (
    new_list_sheets_step as new_list_sheets_step,
)
from ._generated.steps import new_list_workspaces_step as new_list_workspaces_step
from ._generated.steps import new_update_column_step as new_update_column_step
from ._generated.steps import new_update_folder_step as new_update_folder_step
from ._generated.steps import new_update_row_step as new_update_row_step
from ._generated.steps import new_update_sheet_step as new_update_sheet_step
from ._generated.steps import new_update_workspace_step as new_update_workspace_step
from .connection import Connection as Connection
from .models import GetSheetInput as GetSheetInput
from .models import ListSheetsInput as ListSheetsInput
from .models import Sheet as Sheet
from .models import SheetPage as SheetPage

BranchTarget = TypeVar("BranchTarget")

new_list_sheets_step.__doc__ = "Create the typed sheet page Step; unwired optional outcomes fail the Flow."
new_get_sheet_step.__doc__ = "Create the typed sheet lookup Step; unwired optional outcomes fail the Flow."