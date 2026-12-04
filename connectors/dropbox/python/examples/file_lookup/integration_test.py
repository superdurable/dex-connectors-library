# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise Dropbox metadata through a real Dex Worker and Client."""

import asyncio
import json
import os
import tempfile
from datetime import timedelta
from pathlib import Path
from typing import TypeVar
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.dropbox import (
    Client,
    Config,
    Credentials,
    DeletedPath,
    DeletePathInput,
    EnsuredFolder,
    EnsureFolderInput,
    EntryMetadata,
    GetMetadataInput,
    SearchFilesInput,
    SearchFilesPage,
    TransferPathInput,
    new_connection,
)
from dex_connectors.dropbox.dropboxmock import Mock

from .files import CopyPathFlow, DeletePathFlow, EnsureFolderFlow, MovePathFlow, SearchFilesFlow
from .flow import CONNECTION_NAME, GetMetadataFlow


@pytest.mark.asyncio
async def test_metadata_mock_through_real_dex() -> None:
    """Verify Worker routing, typed output, and Attribute persistence."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    mock = Mock()
    flow = GetMetadataFlow(mock.connection())
    registry = dex.Registry([flow], allow_async_handlers=True)
    with tempfile.TemporaryDirectory(prefix="dropbox-python-dex-") as directory:
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(Path(directory) / "blobs"), 1 << 24))
        try:
            worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
            worker_task = asyncio.create_task(worker.start())
            try:
                await worker.wait_pull_registered(timeout=15)
                async with dex.AsyncClient(
                    registry, cache, dex.ClientOptions(server_address=address)
                ) as client:
                    flow_id = f"dropbox-python-metadata-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, GetMetadataInput("/example.txt"))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=20)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(EntryMetadata) == EntryMetadata(
                        "id:example", "example.txt", "/example.txt", "file"
                    )
            finally:
                await worker.stop()
                await worker_task
        finally:
            cache.close()


@pytest.mark.asyncio
async def test_file_management_flows(tmp_path: Path) -> None:
    """Exercise all new Flows and the copy read-back boundary through Dex."""
    calls: list[str] = []
    source_path = "/project/source.txt"
    copied_path = "/project/copy.txt"
    moved_path = "/project/moved.txt"
    folder_path = "/project"
    file_id = "id:copied"

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.headers["Authorization"] == "Bearer inert-dropbox-access-token"
        operation = request.url.path.rsplit("/", 1)[-1]
        calls.append(operation)
        payload = json.loads(request.content)

        if operation == "search_v2":
            assert payload == {"query": "source", "options": {"max_results": 2, "path": folder_path}}
            return httpx.Response(
                200,
                json={
                    "has_more": False,
                    "matches": [
                        {
                            "metadata": {
                                "metadata": {
                                    ".tag": "file",
                                    "id": "id:source",
                                    "name": "source.txt",
                                    "path_display": source_path,
                                }
                            }
                        }
                    ],
                },
            )
        if operation == "create_folder_v2":
            assert payload == {"path": folder_path, "autorename": False}
            return httpx.Response(409, json={"error_summary": "path/conflict/folder/"})
        if operation == "get_metadata":
            assert payload == {"path": copied_path}
            return httpx.Response(409, json={"error_summary": "path/not_found/"})
        if operation == "delete_v2":
            assert payload == {"path": moved_path}
            return httpx.Response(409, json={"error_summary": "path_lookup/not_found/"})
        assert operation in ("copy_v2", "move_v2")
        is_copy = operation == "copy_v2"
        destination = copied_path if is_copy else moved_path
        assert payload == {
            "from_path": source_path if is_copy else copied_path,
            "to_path": destination,
            "autorename": False,
        }
        if is_copy and calls.count(operation) == 1:
            return httpx.Response(500)
        return httpx.Response(
            200,
            json={
                "metadata": {
                    ".tag": "file",
                    "id": file_id,
                    "name": destination.rsplit("/", 1)[-1],
                    "path_display": destination,
                }
            },
        )

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("dropbox", CONNECTION_NAME)
    credential = Credentials(
        "inert-app",
        SecretString("inert-app-secret"),
        SecretString("inert-dropbox-access-token"),
        SecretString("inert-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_connection(
            Client(
                Config(base_url="http://127.0.0.1:12345"),
                StaticCredentialProvider({reference: credential}),
                http_client,
            ),
            reference,
        )
        search = SearchFilesFlow(connection)
        ensure = EnsureFolderFlow(connection)
        copy = CopyPathFlow(connection)
        move = MovePathFlow(connection)
        remove = DeletePathFlow(connection)
        registry = dex.Registry([search, ensure, copy, move, remove], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                found = await _run_file_flow(
                    client, search, SearchFilesInput("source", folder_path, 2), SearchFilesPage
                )
                folder = await _run_file_flow(client, ensure, EnsureFolderInput(folder_path), EnsuredFolder)
                copied = await _run_file_flow(
                    client, copy, TransferPathInput(source_path, copied_path), EntryMetadata
                )
                moved = await _run_file_flow(
                    client, move, TransferPathInput(copied_path, moved_path), EntryMetadata
                )
                deleted = await _run_file_flow(client, remove, DeletePathInput(moved_path), DeletedPath)
                assert found.entries[0].path_display == source_path
                assert folder.path == folder_path
                assert copied.path_display == copied_path and copied.id == file_id
                assert moved.path_display == moved_path and moved.id == file_id
                assert deleted.path == moved_path
                assert calls == [
                    "search_v2",
                    "create_folder_v2",
                    "copy_v2",
                    "get_metadata",
                    "copy_v2",
                    "move_v2",
                    "delete_v2",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


async def _run_file_flow(
    client: dex.AsyncClient, flow: dex.Flow[_Input], input: _Input, output_type: type[_Output]
) -> _Output:
    flow_id = f"dropbox-files-python-{uuid4().hex}"
    await client.start_flow(flow, flow_id, input)
    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
    return result.single_output(output_type)
