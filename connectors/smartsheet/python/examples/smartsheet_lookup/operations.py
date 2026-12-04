# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Smartsheet metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.smartsheet import (
    ColumnPage,
    ColumnSummary,
    Connection,
    FolderSummary,
    GetColumnInput,
    GetFolderInput,
    GetRowInput,
    GetWorkspaceInput,
    ListColumnsInput,
    ListWorkspacesInput,
    SheetRow,
    WorkspacePage,
    WorkspaceSummary,
    new_get_column_step,
    new_get_folder_step,
    new_get_row_step,
    new_get_workspace_step,
    new_list_columns_step,
    new_list_workspaces_step,
)

CONNECTION_NAME = "smartsheet"


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _GetRowCompleted(dex.Step[QueryResult[SheetRow]]):
    def get_step_type(self) -> str:
        return "SmartsheetGetRowCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SheetRow]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRowFlow(dex.Flow[GetRowInput]):
    """Read one row and its cells from a sheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRowCompleted()
        self._operation = new_get_row_step(
            step_type="SmartsheetGetRow",
            step_input_type=GetRowInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Read one row and its cells from a sheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetGetRowPython"

    def get_steps(self) -> dex.StepList[GetRowInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _ListColumnsCompleted(dex.Step[QueryResult[ColumnPage]]):
    def get_step_type(self) -> str:
        return "SmartsheetListColumnsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ColumnPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListColumnsFlow(dex.Flow[ListColumnsInput]):
    """List a sheet's columns one page at a time."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListColumnsCompleted()
        self._operation = new_list_columns_step(
            step_type="SmartsheetListColumns",
            step_input_type=ListColumnsInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "List a sheet's columns one page at a time.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetListColumnsPython"

    def get_steps(self) -> dex.StepList[ListColumnsInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _GetColumnCompleted(dex.Step[QueryResult[ColumnSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetGetColumnCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ColumnSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetColumnFlow(dex.Flow[GetColumnInput]):
    """Get one column definition from a sheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetColumnCompleted()
        self._operation = new_get_column_step(
            step_type="SmartsheetGetColumn",
            step_input_type=GetColumnInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Get one column definition from a sheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetGetColumnPython"

    def get_steps(self) -> dex.StepList[GetColumnInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _GetFolderCompleted(dex.Step[QueryResult[FolderSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetGetFolderCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FolderSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetFolderFlow(dex.Flow[GetFolderInput]):
    """Get one folder's metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetFolderCompleted()
        self._operation = new_get_folder_step(
            step_type="SmartsheetGetFolder",
            step_input_type=GetFolderInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Get one folder's metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetGetFolderPython"

    def get_steps(self) -> dex.StepList[GetFolderInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _ListWorkspacesCompleted(dex.Step[QueryResult[WorkspacePage]]):
    def get_step_type(self) -> str:
        return "SmartsheetListWorkspacesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[WorkspacePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListWorkspacesFlow(dex.Flow[ListWorkspacesInput]):
    """List accessible workspaces with token pagination."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListWorkspacesCompleted()
        self._operation = new_list_workspaces_step(
            step_type="SmartsheetListWorkspaces",
            step_input_type=ListWorkspacesInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "List accessible workspaces with token pagination.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetListWorkspacesPython"

    def get_steps(self) -> dex.StepList[ListWorkspacesInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _GetWorkspaceCompleted(dex.Step[QueryResult[WorkspaceSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetGetWorkspaceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[WorkspaceSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetWorkspaceFlow(dex.Flow[GetWorkspaceInput]):
    """Get one workspace's metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetWorkspaceCompleted()
        self._operation = new_get_workspace_step(
            step_type="SmartsheetGetWorkspace",
            step_input_type=GetWorkspaceInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Get one workspace's metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetGetWorkspacePython"

    def get_steps(self) -> dex.StepList[GetWorkspaceInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
