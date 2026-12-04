# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Dropbox file management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.dropbox import (
    Connection,
    DeletedPath,
    DeletePathInput,
    EnsuredFolder,
    EnsureFolderInput,
    EntryMetadata,
    SearchFilesInput,
    SearchFilesPage,
    TransferPathInput,
    new_copy_path_step,
    new_delete_path_step,
    new_ensure_folder_step,
    new_move_path_step,
    new_search_files_step,
)

CONNECTION_NAME = "dropbox"


# dex:group group-id:dropbox-files group-label:"Dropbox files"
# dex:explanation text:"Return the found result."
class _SearchFilesCompleted(dex.Step[QueryResult[SearchFilesPage]]):
    def execute(self, context: dex.Context, input: QueryResult[SearchFilesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchFilesFlow(dex.Flow[SearchFilesInput]):
    """Search one page of file and folder names."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchFilesCompleted()
        self._operation = new_search_files_step(
            step_type="DropboxSearchFiles",
            step_input_type=SearchFilesInput,
            annotations={
                "groupId": "dropbox-files",
                "groupLabel": "Dropbox files",
                "explanation": "Search one page of file and folder names.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSearchFilesPython"

    def get_steps(self) -> dex.StepList[SearchFilesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-files group-label:"Dropbox files"
# dex:explanation text:"Return the ensured result."
class _EnsureFolderCompleted(dex.Step[MutationResult[EnsuredFolder]]):
    def execute(self, context: dex.Context, input: MutationResult[EnsuredFolder]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class EnsureFolderFlow(dex.Flow[EnsureFolderInput]):
    """Ensure a folder exists at the requested path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _EnsureFolderCompleted()
        self._operation = new_ensure_folder_step(
            step_type="DropboxEnsureFolder",
            step_input_type=EnsureFolderInput,
            annotations={
                "groupId": "dropbox-files",
                "groupLabel": "Dropbox files",
                "explanation": "Ensure a folder exists at the requested path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            ensured=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxEnsureFolderPython"

    def get_steps(self) -> dex.StepList[EnsureFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-files group-label:"Dropbox files"
# dex:explanation text:"Return the deleted result."
class _DeletePathCompleted(dex.Step[MutationResult[DeletedPath]]):
    def execute(self, context: dex.Context, input: MutationResult[DeletedPath]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePathFlow(dex.Flow[DeletePathInput]):
    """Ensure the requested file or folder is absent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePathCompleted()
        self._operation = new_delete_path_step(
            step_type="DropboxDeletePath",
            step_input_type=DeletePathInput,
            annotations={
                "groupId": "dropbox-files",
                "groupLabel": "Dropbox files",
                "explanation": "Ensure the requested file or folder is absent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxDeletePathPython"

    def get_steps(self) -> dex.StepList[DeletePathInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-files group-label:"Dropbox files"
# dex:explanation text:"Return the copied result."
class _CopyPathCompleted(dex.Step[MutationResult[EntryMetadata]]):
    def execute(self, context: dex.Context, input: MutationResult[EntryMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CopyPathFlow(dex.Flow[TransferPathInput]):
    """Copy an entry to an exact destination path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CopyPathCompleted()
        self._operation = new_copy_path_step(
            step_type="DropboxCopyPath",
            step_input_type=TransferPathInput,
            annotations={
                "groupId": "dropbox-files",
                "groupLabel": "Dropbox files",
                "explanation": "Copy an entry to an exact destination path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            copied=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxCopyPathPython"

    def get_steps(self) -> dex.StepList[TransferPathInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-files group-label:"Dropbox files"
# dex:explanation text:"Return the moved result."
class _MovePathCompleted(dex.Step[MutationResult[EntryMetadata]]):
    def execute(self, context: dex.Context, input: MutationResult[EntryMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MovePathFlow(dex.Flow[TransferPathInput]):
    """Move an entry to an exact destination path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _MovePathCompleted()
        self._operation = new_move_path_step(
            step_type="DropboxMovePath",
            step_input_type=TransferPathInput,
            annotations={
                "groupId": "dropbox-files",
                "groupLabel": "Dropbox files",
                "explanation": "Move an entry to an exact destination path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            moved=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxMovePathPython"

    def get_steps(self) -> dex.StepList[TransferPathInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
