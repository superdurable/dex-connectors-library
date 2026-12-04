# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Smartsheet write Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.smartsheet import (
    AddColumnInput,
    AddRowInput,
    ColumnSummary,
    Connection,
    CreateFolderInFolderInput,
    CreateFolderInWorkspaceInput,
    CreateSheetInFolderInput,
    CreateSheetInWorkspaceInput,
    CreateWorkspaceInput,
    DeleteColumnInput,
    DeleteColumnOutput,
    DeleteFolderInput,
    DeleteFolderOutput,
    DeleteRowInput,
    DeleteRowOutput,
    DeleteSheetInput,
    DeleteSheetOutput,
    DeleteWorkspaceInput,
    DeleteWorkspaceOutput,
    FolderSummary,
    SheetRow,
    SheetSummary,
    UpdateColumnInput,
    UpdateFolderInput,
    UpdateRowInput,
    UpdateSheetInput,
    UpdateWorkspaceInput,
    WorkspaceSummary,
    new_add_column_step,
    new_add_row_step,
    new_create_folder_in_folder_step,
    new_create_folder_in_workspace_step,
    new_create_sheet_in_folder_step,
    new_create_sheet_in_workspace_step,
    new_create_workspace_step,
    new_delete_column_step,
    new_delete_folder_step,
    new_delete_row_step,
    new_delete_sheet_step,
    new_delete_workspace_step,
    new_update_column_step,
    new_update_folder_step,
    new_update_row_step,
    new_update_sheet_step,
    new_update_workspace_step,
)

CONNECTION_NAME = "smartsheet"


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _AddRowCompleted(dex.Step[MutationResult[SheetRow]]):
    def get_step_type(self) -> str:
        return "SmartsheetAddRowCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SheetRow]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddRowFlow(dex.Flow[AddRowInput]):
    """Append one text-cell row to a sheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddRowCompleted()
        self._operation = new_add_row_step(
            step_type="SmartsheetAddRow",
            step_input_type=AddRowInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Append one text-cell row to a sheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetAddRowPython"

    def get_steps(self) -> dex.StepList[AddRowInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _UpdateRowCompleted(dex.Step[MutationResult[SheetRow]]):
    def get_step_type(self) -> str:
        return "SmartsheetUpdateRowCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SheetRow]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateRowFlow(dex.Flow[UpdateRowInput]):
    """Replace text values in one row's cells."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateRowCompleted()
        self._operation = new_update_row_step(
            step_type="SmartsheetUpdateRow",
            step_input_type=UpdateRowInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Replace text values in one row's cells.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetUpdateRowPython"

    def get_steps(self) -> dex.StepList[UpdateRowInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _DeleteRowCompleted(dex.Step[MutationResult[DeleteRowOutput]]):
    def get_step_type(self) -> str:
        return "SmartsheetDeleteRowCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteRowOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteRowFlow(dex.Flow[DeleteRowInput]):
    """Remove one row from a sheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteRowCompleted()
        self._operation = new_delete_row_step(
            step_type="SmartsheetDeleteRow",
            step_input_type=DeleteRowInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Remove one row from a sheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetDeleteRowPython"

    def get_steps(self) -> dex.StepList[DeleteRowInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _CreateSheetInWorkspaceCompleted(dex.Step[MutationResult[SheetSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetCreateSheetInWorkspaceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SheetSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSheetInWorkspaceFlow(dex.Flow[CreateSheetInWorkspaceInput]):
    """Create a sheet with one primary text column at a workspace top level."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSheetInWorkspaceCompleted()
        self._operation = new_create_sheet_in_workspace_step(
            step_type="SmartsheetCreateSheetInWorkspace",
            step_input_type=CreateSheetInWorkspaceInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Create a sheet with one primary text column at a workspace top level.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetCreateSheetInWorkspacePython"

    def get_steps(self) -> dex.StepList[CreateSheetInWorkspaceInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _CreateSheetInFolderCompleted(dex.Step[MutationResult[SheetSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetCreateSheetInFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SheetSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSheetInFolderFlow(dex.Flow[CreateSheetInFolderInput]):
    """Create a sheet with one primary text column in a folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSheetInFolderCompleted()
        self._operation = new_create_sheet_in_folder_step(
            step_type="SmartsheetCreateSheetInFolder",
            step_input_type=CreateSheetInFolderInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Create a sheet with one primary text column in a folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetCreateSheetInFolderPython"

    def get_steps(self) -> dex.StepList[CreateSheetInFolderInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _UpdateSheetCompleted(dex.Step[MutationResult[SheetSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetUpdateSheetCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SheetSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSheetFlow(dex.Flow[UpdateSheetInput]):
    """Replace a sheet's display name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSheetCompleted()
        self._operation = new_update_sheet_step(
            step_type="SmartsheetUpdateSheet",
            step_input_type=UpdateSheetInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Replace a sheet's display name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetUpdateSheetPython"

    def get_steps(self) -> dex.StepList[UpdateSheetInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _DeleteSheetCompleted(dex.Step[MutationResult[DeleteSheetOutput]]):
    def get_step_type(self) -> str:
        return "SmartsheetDeleteSheetCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteSheetOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSheetFlow(dex.Flow[DeleteSheetInput]):
    """Delete one sheet by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSheetCompleted()
        self._operation = new_delete_sheet_step(
            step_type="SmartsheetDeleteSheet",
            step_input_type=DeleteSheetInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Delete one sheet by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetDeleteSheetPython"

    def get_steps(self) -> dex.StepList[DeleteSheetInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _AddColumnCompleted(dex.Step[MutationResult[ColumnSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetAddColumnCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ColumnSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddColumnFlow(dex.Flow[AddColumnInput]):
    """Add one text/number column to a sheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddColumnCompleted()
        self._operation = new_add_column_step(
            step_type="SmartsheetAddColumn",
            step_input_type=AddColumnInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Add one text/number column to a sheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetAddColumnPython"

    def get_steps(self) -> dex.StepList[AddColumnInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _UpdateColumnCompleted(dex.Step[MutationResult[ColumnSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetUpdateColumnCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ColumnSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateColumnFlow(dex.Flow[UpdateColumnInput]):
    """Rename one column without changing its type."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateColumnCompleted()
        self._operation = new_update_column_step(
            step_type="SmartsheetUpdateColumn",
            step_input_type=UpdateColumnInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Rename one column without changing its type.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetUpdateColumnPython"

    def get_steps(self) -> dex.StepList[UpdateColumnInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _DeleteColumnCompleted(dex.Step[MutationResult[DeleteColumnOutput]]):
    def get_step_type(self) -> str:
        return "SmartsheetDeleteColumnCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteColumnOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteColumnFlow(dex.Flow[DeleteColumnInput]):
    """Delete one column from a sheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteColumnCompleted()
        self._operation = new_delete_column_step(
            step_type="SmartsheetDeleteColumn",
            step_input_type=DeleteColumnInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Delete one column from a sheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetDeleteColumnPython"

    def get_steps(self) -> dex.StepList[DeleteColumnInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _CreateFolderInWorkspaceCompleted(dex.Step[MutationResult[FolderSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetCreateFolderInWorkspaceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FolderSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateFolderInWorkspaceFlow(dex.Flow[CreateFolderInWorkspaceInput]):
    """Create one folder in a workspace."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateFolderInWorkspaceCompleted()
        self._operation = new_create_folder_in_workspace_step(
            step_type="SmartsheetCreateFolderInWorkspace",
            step_input_type=CreateFolderInWorkspaceInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Create one folder in a workspace.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetCreateFolderInWorkspacePython"

    def get_steps(self) -> dex.StepList[CreateFolderInWorkspaceInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _CreateFolderInFolderCompleted(dex.Step[MutationResult[FolderSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetCreateFolderInFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FolderSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateFolderInFolderFlow(dex.Flow[CreateFolderInFolderInput]):
    """Create one nested folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateFolderInFolderCompleted()
        self._operation = new_create_folder_in_folder_step(
            step_type="SmartsheetCreateFolderInFolder",
            step_input_type=CreateFolderInFolderInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Create one nested folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetCreateFolderInFolderPython"

    def get_steps(self) -> dex.StepList[CreateFolderInFolderInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _UpdateFolderCompleted(dex.Step[MutationResult[FolderSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetUpdateFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FolderSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateFolderFlow(dex.Flow[UpdateFolderInput]):
    """Rename one folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateFolderCompleted()
        self._operation = new_update_folder_step(
            step_type="SmartsheetUpdateFolder",
            step_input_type=UpdateFolderInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Rename one folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetUpdateFolderPython"

    def get_steps(self) -> dex.StepList[UpdateFolderInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _DeleteFolderCompleted(dex.Step[MutationResult[DeleteFolderOutput]]):
    def get_step_type(self) -> str:
        return "SmartsheetDeleteFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteFolderOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFolderFlow(dex.Flow[DeleteFolderInput]):
    """Delete one folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFolderCompleted()
        self._operation = new_delete_folder_step(
            step_type="SmartsheetDeleteFolder",
            step_input_type=DeleteFolderInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Delete one folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetDeleteFolderPython"

    def get_steps(self) -> dex.StepList[DeleteFolderInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _CreateWorkspaceCompleted(dex.Step[MutationResult[WorkspaceSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetCreateWorkspaceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WorkspaceSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateWorkspaceFlow(dex.Flow[CreateWorkspaceInput]):
    """Create one workspace."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateWorkspaceCompleted()
        self._operation = new_create_workspace_step(
            step_type="SmartsheetCreateWorkspace",
            step_input_type=CreateWorkspaceInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Create one workspace.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetCreateWorkspacePython"

    def get_steps(self) -> dex.StepList[CreateWorkspaceInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _UpdateWorkspaceCompleted(dex.Step[MutationResult[WorkspaceSummary]]):
    def get_step_type(self) -> str:
        return "SmartsheetUpdateWorkspaceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WorkspaceSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateWorkspaceFlow(dex.Flow[UpdateWorkspaceInput]):
    """Rename one workspace."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateWorkspaceCompleted()
        self._operation = new_update_workspace_step(
            step_type="SmartsheetUpdateWorkspace",
            step_input_type=UpdateWorkspaceInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Rename one workspace.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetUpdateWorkspacePython"

    def get_steps(self) -> dex.StepList[UpdateWorkspaceInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:smartsheet group-label:"Smartsheet"
# dex:explanation text:"Return the successful result."
class _DeleteWorkspaceCompleted(dex.Step[MutationResult[DeleteWorkspaceOutput]]):
    def get_step_type(self) -> str:
        return "SmartsheetDeleteWorkspaceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteWorkspaceOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteWorkspaceFlow(dex.Flow[DeleteWorkspaceInput]):
    """Delete one workspace."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteWorkspaceCompleted()
        self._operation = new_delete_workspace_step(
            step_type="SmartsheetDeleteWorkspace",
            step_input_type=DeleteWorkspaceInput,
            annotations={
                "groupId": "smartsheet",
                "groupLabel": "Smartsheet",
                "explanation": "Delete one workspace.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SmartsheetDeleteWorkspacePython"

    def get_steps(self) -> dex.StepList[DeleteWorkspaceInput]:
        """Register the Smartsheet operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
