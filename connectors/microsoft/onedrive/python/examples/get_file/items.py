# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable OneDrive item management Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.microsoft_onedrive import (
    Connection,
    CopyFileInput,
    CopyFileOutput,
    DeleteItemInput,
    DeleteItemOutput,
    MoveItemInput,
    MoveItemOutput,
    RenameItemInput,
    RenameItemOutput,
    new_copy_file_step,
    new_delete_item_step,
    new_move_item_step,
    new_rename_item_step,
)

CONNECTION_NAME = "onedrive-files"


# dex:group group-id:onedrive-items group-label:"OneDrive items"
# dex:explanation text:"Return the queued result."
class _CopyFileCompleted(dex.Step[MutationResult[CopyFileOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[CopyFileOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CopyFileFlow(dex.Flow[CopyFileInput]):
    """Queue a copy after checking the destination path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CopyFileCompleted()
        self._operation = new_copy_file_step(
            step_type="OneDriveCopyFile",
            step_input_type=CopyFileInput,
            annotations={
                "groupId": "onedrive-items",
                "groupLabel": "OneDrive items",
                "explanation": "Queue a copy after checking the destination path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            queued=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneDriveCopyFilePython"

    def get_steps(self) -> dex.StepList[CopyFileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onedrive-items group-label:"OneDrive items"
# dex:explanation text:"Return the renamed result."
class _RenameItemCompleted(dex.Step[MutationResult[RenameItemOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[RenameItemOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RenameItemFlow(dex.Flow[RenameItemInput]):
    """Set the absolute name of a file or folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RenameItemCompleted()
        self._operation = new_rename_item_step(
            step_type="OneDriveRenameItem",
            step_input_type=RenameItemInput,
            annotations={
                "groupId": "onedrive-items",
                "groupLabel": "OneDrive items",
                "explanation": "Set the absolute name of a file or folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            renamed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneDriveRenameItemPython"

    def get_steps(self) -> dex.StepList[RenameItemInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onedrive-items group-label:"OneDrive items"
# dex:explanation text:"Return the moved result."
class _MoveItemCompleted(dex.Step[MutationResult[MoveItemOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[MoveItemOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MoveItemFlow(dex.Flow[MoveItemInput]):
    """Move a file or folder to the requested parent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _MoveItemCompleted()
        self._operation = new_move_item_step(
            step_type="OneDriveMoveItem",
            step_input_type=MoveItemInput,
            annotations={
                "groupId": "onedrive-items",
                "groupLabel": "OneDrive items",
                "explanation": "Move a file or folder to the requested parent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            moved=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneDriveMoveItemPython"

    def get_steps(self) -> dex.StepList[MoveItemInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onedrive-items group-label:"OneDrive items"
# dex:explanation text:"Return the deleted result."
class _DeleteItemCompleted(dex.Step[MutationResult[DeleteItemOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[DeleteItemOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteItemFlow(dex.Flow[DeleteItemInput]):
    """Move the item to the recycle bin."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteItemCompleted()
        self._operation = new_delete_item_step(
            step_type="OneDriveDeleteItem",
            step_input_type=DeleteItemInput,
            annotations={
                "groupId": "onedrive-items",
                "groupLabel": "OneDrive items",
                "explanation": "Move the item to the recycle bin.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneDriveDeleteItemPython"

    def get_steps(self) -> dex.StepList[DeleteItemInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
