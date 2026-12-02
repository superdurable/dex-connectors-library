# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Box file and folder management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.box import (
    BoxFile,
    BoxFolder,
    BoxItemPage,
    Connection,
    CopyBoxFileInput,
    CopyBoxFolderInput,
    CreateBoxFileInput,
    CreateBoxFolderInput,
    CreatedBoxFile,
    CreatedBoxItem,
    DeletedBoxItem,
    DeleteFileInput,
    DeleteFolderInput,
    GetFileInput,
    GetFolderInput,
    ListFolderItemsInput,
    SearchFilesInput,
    SearchFoldersInput,
    ShareBoxFileInput,
    ShareBoxFolderInput,
    UpdateBoxFileInput,
    UpdateBoxFolderInput,
    UpdatedBoxItem,
    new_copy_file_step,
    new_copy_folder_step,
    new_create_file_step,
    new_create_folder_step,
    new_delete_file_step,
    new_delete_folder_step,
    new_get_file_step,
    new_get_folder_step,
    new_list_folder_items_step,
    new_search_files_step,
    new_search_folders_step,
    new_share_file_step,
    new_share_folder_step,
    new_update_file_step,
    new_update_folder_step,
)

CONNECTION_NAME = "box"


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the created result."
class _CreateFolderCompleted(dex.Step[MutationResult[CreatedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxCreateFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateFolderFlow(dex.Flow[CreateBoxFolderInput]):
    """Create one named Box folder under a parent folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateFolderCompleted()
        self._operation = new_create_folder_step(
            step_type="BoxCreateFolder",
            step_input_type=CreateBoxFolderInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Create one named Box folder under a parent folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxCreateFolderPython"

    def get_steps(self) -> dex.StepList[CreateBoxFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the copied result."
class _CopyFileCompleted(dex.Step[MutationResult[CreatedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxCopyFileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CopyFileFlow(dex.Flow[CopyBoxFileInput]):
    """Copy a Box file to a parent folder under an explicit name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CopyFileCompleted()
        self._operation = new_copy_file_step(
            step_type="BoxCopyFile",
            step_input_type=CopyBoxFileInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Copy a Box file to a parent folder under an explicit name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            copied=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxCopyFilePython"

    def get_steps(self) -> dex.StepList[CopyBoxFileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the copied result."
class _CopyFolderCompleted(dex.Step[MutationResult[CreatedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxCopyFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CopyFolderFlow(dex.Flow[CopyBoxFolderInput]):
    """Copy a Box folder to a parent folder under an explicit name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CopyFolderCompleted()
        self._operation = new_copy_folder_step(
            step_type="BoxCopyFolder",
            step_input_type=CopyBoxFolderInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Copy a Box folder to a parent folder under an explicit name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            copied=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxCopyFolderPython"

    def get_steps(self) -> dex.StepList[CopyBoxFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the updated result."
class _UpdateFileCompleted(dex.Step[MutationResult[UpdatedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxUpdateFileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateFileFlow(dex.Flow[UpdateBoxFileInput]):
    """Update the name, parent folder, or shared link audience of a Box file."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateFileCompleted()
        self._operation = new_update_file_step(
            step_type="BoxUpdateFile",
            step_input_type=UpdateBoxFileInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Update the name, parent folder, or shared link audience of a Box file.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxUpdateFilePython"

    def get_steps(self) -> dex.StepList[UpdateBoxFileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the updated result."
class _UpdateFolderCompleted(dex.Step[MutationResult[UpdatedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxUpdateFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateFolderFlow(dex.Flow[UpdateBoxFolderInput]):
    """Update the name, parent folder, or shared link audience of a Box folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateFolderCompleted()
        self._operation = new_update_folder_step(
            step_type="BoxUpdateFolder",
            step_input_type=UpdateBoxFolderInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Update the name, parent folder, or shared link audience of a Box folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxUpdateFolderPython"

    def get_steps(self) -> dex.StepList[UpdateBoxFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the shared result."
class _ShareFileCompleted(dex.Step[MutationResult[UpdatedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxShareFileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ShareFileFlow(dex.Flow[ShareBoxFileInput]):
    """Set the audience for the shared link of a Box file."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ShareFileCompleted()
        self._operation = new_share_file_step(
            step_type="BoxShareFile",
            step_input_type=ShareBoxFileInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Set the audience for the shared link of a Box file.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            shared=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxShareFilePython"

    def get_steps(self) -> dex.StepList[ShareBoxFileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the shared result."
class _ShareFolderCompleted(dex.Step[MutationResult[UpdatedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxShareFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ShareFolderFlow(dex.Flow[ShareBoxFolderInput]):
    """Set the audience for the shared link of a Box folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ShareFolderCompleted()
        self._operation = new_share_folder_step(
            step_type="BoxShareFolder",
            step_input_type=ShareBoxFolderInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Set the audience for the shared link of a Box folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            shared=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxShareFolderPython"

    def get_steps(self) -> dex.StepList[ShareBoxFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the created result."
class _CreateFileCompleted(dex.Step[MutationResult[CreatedBoxFile]]):
    def get_step_type(self) -> str:
        return "BoxCreateFileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedBoxFile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateFileFlow(dex.Flow[CreateBoxFileInput]):
    """Upload one new bounded file under a Box folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateFileCompleted()
        self._operation = new_create_file_step(
            step_type="BoxCreateFile",
            step_input_type=CreateBoxFileInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Upload one new bounded file under a Box folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxCreateFilePython"

    def get_steps(self) -> dex.StepList[CreateBoxFileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the found result."
class _GetFileCompleted(dex.Step[QueryResult[BoxFile]]):
    def get_step_type(self) -> str:
        return "BoxGetFileCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BoxFile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetFileFlow(dex.Flow[GetFileInput]):
    """Read selected metadata for one Box file."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetFileCompleted()
        self._operation = new_get_file_step(
            step_type="BoxGetFile",
            step_input_type=GetFileInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Read selected metadata for one Box file.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxGetFilePython"

    def get_steps(self) -> dex.StepList[GetFileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the found result."
class _GetFolderCompleted(dex.Step[QueryResult[BoxFolder]]):
    def get_step_type(self) -> str:
        return "BoxGetFolderCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BoxFolder]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetFolderFlow(dex.Flow[GetFolderInput]):
    """Read selected metadata for one Box folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetFolderCompleted()
        self._operation = new_get_folder_step(
            step_type="BoxGetFolder",
            step_input_type=GetFolderInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Read selected metadata for one Box folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxGetFolderPython"

    def get_steps(self) -> dex.StepList[GetFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the listed result."
class _ListFolderItemsCompleted(dex.Step[QueryResult[BoxItemPage]]):
    def get_step_type(self) -> str:
        return "BoxListFolderItemsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BoxItemPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListFolderItemsFlow(dex.Flow[ListFolderItemsInput]):
    """List one page of files and folders in a Box folder."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListFolderItemsCompleted()
        self._operation = new_list_folder_items_step(
            step_type="BoxListFolderItems",
            step_input_type=ListFolderItemsInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "List one page of files and folders in a Box folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxListFolderItemsPython"

    def get_steps(self) -> dex.StepList[ListFolderItemsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the found result."
class _SearchFilesCompleted(dex.Step[QueryResult[BoxItemPage]]):
    def get_step_type(self) -> str:
        return "BoxSearchFilesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BoxItemPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchFilesFlow(dex.Flow[SearchFilesInput]):
    """Search accessible Box files by a text query."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchFilesCompleted()
        self._operation = new_search_files_step(
            step_type="BoxSearchFiles",
            step_input_type=SearchFilesInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Search accessible Box files by a text query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxSearchFilesPython"

    def get_steps(self) -> dex.StepList[SearchFilesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the found result."
class _SearchFoldersCompleted(dex.Step[QueryResult[BoxItemPage]]):
    def get_step_type(self) -> str:
        return "BoxSearchFoldersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BoxItemPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchFoldersFlow(dex.Flow[SearchFoldersInput]):
    """Search accessible Box folders by a text query."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchFoldersCompleted()
        self._operation = new_search_folders_step(
            step_type="BoxSearchFolders",
            step_input_type=SearchFoldersInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Search accessible Box folders by a text query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxSearchFoldersPython"

    def get_steps(self) -> dex.StepList[SearchFoldersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the deleted result."
class _DeleteFileCompleted(dex.Step[MutationResult[DeletedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxDeleteFileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFileFlow(dex.Flow[DeleteFileInput]):
    """Delete one Box file by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFileCompleted()
        self._operation = new_delete_file_step(
            step_type="BoxDeleteFile",
            step_input_type=DeleteFileInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Delete one Box file by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxDeleteFilePython"

    def get_steps(self) -> dex.StepList[DeleteFileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:box-management group-label:"Box"
# dex:explanation text:"Return the deleted result."
class _DeleteFolderCompleted(dex.Step[MutationResult[DeletedBoxItem]]):
    def get_step_type(self) -> str:
        return "BoxDeleteFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedBoxItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFolderFlow(dex.Flow[DeleteFolderInput]):
    """Delete one empty Box folder by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFolderCompleted()
        self._operation = new_delete_folder_step(
            step_type="BoxDeleteFolder",
            step_input_type=DeleteFolderInput,
            annotations={
                "groupId": "box-management",
                "groupLabel": "Box",
                "explanation": "Delete one empty Box folder by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BoxDeleteFolderPython"

    def get_steps(self) -> dex.StepList[DeleteFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
