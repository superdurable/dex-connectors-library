# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable AzureBlob read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.microsoft_azure_blob import (
    BlobDeleteResult,
    BlobsPage,
    BlobWriteResult,
    Connection,
    ContainerDeleteResult,
    ContainerProperties,
    ContainersPage,
    ContainerWriteResult,
    CreateContainerInput,
    DeleteBlobInput,
    DeleteContainerInput,
    GetContainerInput,
    ListBlobsInput,
    ListContainersInput,
    PutBlobInput,
    new_create_container_step,
    new_delete_blob_step,
    new_delete_container_step,
    new_get_container_step,
    new_list_blobs_step,
    new_list_containers_step,
    new_put_blob_step,
)

CONNECTION_NAME = "microsoft-azure-blob"


# dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
# dex:explanation text:"Return the listed result."
class _ListContainersCompleted(dex.Step[QueryResult[ContainersPage]]):
    def get_step_type(self) -> str:
        return "AzureBlobListContainersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContainersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContainersFlow(dex.Flow[ListContainersInput]):
    """List one bounded page of Azure Blob containers."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContainersCompleted()
        self._operation = new_list_containers_step(
            step_type="AzureBlobListContainers",
            step_input_type=ListContainersInput,
            annotations={
                "groupId": "microsoft-azure-blob",
                "groupLabel": "Azure Blob Storage",
                "explanation": "List one bounded page of Azure Blob containers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AzureBlobListContainersPython"

    def get_steps(self) -> dex.StepList[ListContainersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
# dex:explanation text:"Return the found result."
class _GetContainerCompleted(dex.Step[QueryResult[ContainerProperties]]):
    def get_step_type(self) -> str:
        return "AzureBlobGetContainerCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContainerProperties]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContainerFlow(dex.Flow[GetContainerInput]):
    """Read ETag and modification time for an Azure Blob container."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetContainerCompleted()
        self._operation = new_get_container_step(
            step_type="AzureBlobGetContainer",
            step_input_type=GetContainerInput,
            annotations={
                "groupId": "microsoft-azure-blob",
                "groupLabel": "Azure Blob Storage",
                "explanation": "Read ETag and modification time for an Azure Blob container.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AzureBlobGetContainerPython"

    def get_steps(self) -> dex.StepList[GetContainerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
# dex:explanation text:"Return the created result."
class _CreateContainerCompleted(dex.Step[MutationResult[ContainerWriteResult]]):
    def get_step_type(self) -> str:
        return "AzureBlobCreateContainerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContainerWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContainerFlow(dex.Flow[CreateContainerInput]):
    """Create a uniquely named Azure Blob container."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContainerCompleted()
        self._operation = new_create_container_step(
            step_type="AzureBlobCreateContainer",
            step_input_type=CreateContainerInput,
            annotations={
                "groupId": "microsoft-azure-blob",
                "groupLabel": "Azure Blob Storage",
                "explanation": "Create a uniquely named Azure Blob container.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AzureBlobCreateContainerPython"

    def get_steps(self) -> dex.StepList[CreateContainerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
# dex:explanation text:"Return the deleted result."
class _DeleteContainerCompleted(dex.Step[MutationResult[ContainerDeleteResult]]):
    def get_step_type(self) -> str:
        return "AzureBlobDeleteContainerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContainerDeleteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContainerFlow(dex.Flow[DeleteContainerInput]):
    """Delete an Azure Blob container and its contents."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContainerCompleted()
        self._operation = new_delete_container_step(
            step_type="AzureBlobDeleteContainer",
            step_input_type=DeleteContainerInput,
            annotations={
                "groupId": "microsoft-azure-blob",
                "groupLabel": "Azure Blob Storage",
                "explanation": "Delete an Azure Blob container and its contents.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AzureBlobDeleteContainerPython"

    def get_steps(self) -> dex.StepList[DeleteContainerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
# dex:explanation text:"Return the listed result."
class _ListBlobsCompleted(dex.Step[QueryResult[BlobsPage]]):
    def get_step_type(self) -> str:
        return "AzureBlobListBlobsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BlobsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBlobsFlow(dex.Flow[ListBlobsInput]):
    """List one bounded page of blobs in an Azure container."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListBlobsCompleted()
        self._operation = new_list_blobs_step(
            step_type="AzureBlobListBlobs",
            step_input_type=ListBlobsInput,
            annotations={
                "groupId": "microsoft-azure-blob",
                "groupLabel": "Azure Blob Storage",
                "explanation": "List one bounded page of blobs in an Azure container.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AzureBlobListBlobsPython"

    def get_steps(self) -> dex.StepList[ListBlobsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
# dex:explanation text:"Return the stored result."
class _PutBlobCompleted(dex.Step[MutationResult[BlobWriteResult]]):
    def get_step_type(self) -> str:
        return "AzureBlobPutBlobCompleted"

    def execute(self, context: dex.Context, input: MutationResult[BlobWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PutBlobFlow(dex.Flow[PutBlobInput]):
    """Replace a block blob with the supplied base64 content."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PutBlobCompleted()
        self._operation = new_put_blob_step(
            step_type="AzureBlobPutBlob",
            step_input_type=PutBlobInput,
            annotations={
                "groupId": "microsoft-azure-blob",
                "groupLabel": "Azure Blob Storage",
                "explanation": "Replace a block blob with the supplied base64 content.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            stored=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AzureBlobPutBlobPython"

    def get_steps(self) -> dex.StepList[PutBlobInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
# dex:explanation text:"Return the deleted result."
class _DeleteBlobCompleted(dex.Step[MutationResult[BlobDeleteResult]]):
    def get_step_type(self) -> str:
        return "AzureBlobDeleteBlobCompleted"

    def execute(self, context: dex.Context, input: MutationResult[BlobDeleteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteBlobFlow(dex.Flow[DeleteBlobInput]):
    """Delete an Azure blob and its snapshots."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteBlobCompleted()
        self._operation = new_delete_blob_step(
            step_type="AzureBlobDeleteBlob",
            step_input_type=DeleteBlobInput,
            annotations={
                "groupId": "microsoft-azure-blob",
                "groupLabel": "Azure Blob Storage",
                "explanation": "Delete an Azure blob and its snapshots.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AzureBlobDeleteBlobPython"

    def get_steps(self) -> dex.StepList[DeleteBlobInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
