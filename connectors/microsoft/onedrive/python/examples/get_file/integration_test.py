# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise getFile through a real Dex Worker and Client."""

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

from dex_connectors.microsoft_onedrive import (
    Client,
    Config,
    CopyFileInput,
    CopyFileOutput,
    Credentials,
    DeleteItemInput,
    DeleteItemOutput,
    DriveItem,
    MoveItemInput,
    MoveItemOutput,
    RenameItemInput,
    RenameItemOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, GetFileFlow, GetFileRequest
from .items import CopyFileFlow, DeleteItemFlow, MoveItemFlow, RenameItemFlow


@pytest.mark.asyncio
async def test_get_file_retries_and_fails_unwired_rejection_in_real_dex() -> None:
    """Cover Worker registration, retry, success, and an optional failure route."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path.endswith("/rejected"):
            return httpx.Response(403, json={"error": {"code": "accessDenied"}})
        if len(requests) == 1:
            return httpx.Response(429, headers={"Retry-After": "1"})
        return httpx.Response(
            200, json={"id": "file-1", "name": "report.txt", "size": 6, "file": {"mimeType": "text/plain"}}
        )

    reference = ConnectionRef("microsoft", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(access_token=SecretString("inert-graph-token"))}
    )
    with tempfile.TemporaryDirectory(prefix="onedrive-python-dex-") as directory:
        async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
            connection = new_connection(
                Client(Config(endpoint="http://127.0.0.1:40692"), credentials, http_client), reference
            )
            flow = GetFileFlow(connection)
            registry = dex.Registry([flow], allow_async_handlers=True)
            cache = dex.open_blob_cache(dex.BlobCacheConfig(str(Path(directory) / "blobs"), 1 << 24))
            try:
                worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
                worker_task = asyncio.create_task(worker.start())
                try:
                    await worker.wait_pull_registered(timeout=15)
                    async with dex.AsyncClient(
                        registry, cache, dex.ClientOptions(server_address=address)
                    ) as client:
                        successful_flow_id = f"onedrive-python-get-{uuid4().hex}"
                        await client.start_flow(
                            flow, successful_flow_id, GetFileRequest("b!teamDriveKey-2", "file-1")
                        )
                        success = await asyncio.wait_for(
                            client.wait_for_flow(successful_flow_id, timedelta(seconds=20)), 30
                        )
                        assert success.status == dex.FlowStatus.COMPLETED, success.error_message
                        assert success.single_output(DriveItem).id == "file-1"
                        assert len(requests) == 2

                        rejected_flow_id = f"onedrive-python-get-{uuid4().hex}"
                        await client.start_flow(
                            flow, rejected_flow_id, GetFileRequest("b!teamDriveKey-2", "rejected")
                        )
                        rejected = await asyncio.wait_for(
                            client.wait_for_flow(rejected_flow_id, timedelta(seconds=20)), 30
                        )
                        assert rejected.status == dex.FlowStatus.FAILED
                        assert "providerRejected" in (rejected.error_message or "")
                finally:
                    await worker.stop()
                    await worker_task
            finally:
                cache.close()
                await connection.aclose()


@pytest.mark.asyncio
async def test_item_management_flows(tmp_path: Path) -> None:
    """Apply each operation through real Dex and retry a rejected copy."""
    drive_id = "synthetic-drive"
    folder_id = "folder-1"
    item_id = "destination-1"
    item_name = "Copy.txt"
    renamed = "Renamed.txt"
    calls: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer inert-graph-token"
        expected = f"/v1.0/drives/{drive_id}/items/"
        if request.method == "GET":
            assert request.url.path == f"{expected}{folder_id}:/{item_name}"
            calls.append("read")
            return httpx.Response(404)
        if request.method == "POST":
            assert request.url.path == f"{expected}source-1/copy"
            assert json.loads(request.content) == {
                "name": item_name,
                "parentReference": {"driveId": drive_id, "id": folder_id},
            }
            calls.append("copy")
            return httpx.Response(503 if calls.count("copy") == 1 else 202)
        assert request.url.path == f"{expected}{item_id}"
        if request.method == "DELETE":
            calls.append("delete")
            return httpx.Response(404)
        assert request.method == "PATCH"
        body = json.loads(request.content)
        parent_id = folder_id
        if "parentReference" in body:
            assert body == {"parentReference": {"id": "archive-folder"}}
            calls.append("move")
            parent_id = "archive-folder"
        else:
            assert body == {"name": renamed}
            calls.append("rename")
        return httpx.Response(
            200,
            json={
                "id": item_id,
                "name": renamed,
                "size": 6,
                "parentReference": {"driveId": drive_id, "id": parent_id},
                "file": {"mimeType": "text/plain"},
            },
        )

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("microsoft", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(access_token=SecretString("inert-graph-token"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_connection(
            Client(Config(endpoint="http://127.0.0.1:40692"), credentials, http_client), reference
        )
        copy = CopyFileFlow(connection)
        rename = RenameItemFlow(connection)
        move = MoveItemFlow(connection)
        remove = DeleteItemFlow(connection)
        registry = dex.Registry([copy, rename, move, remove], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                queued = await _run_item_flow(
                    client,
                    copy,
                    CopyFileInput(drive_id, "source-1", drive_id, folder_id, item_name),
                    CopyFileOutput,
                )
                assert queued.is_queued and not queued.item_id
                labeled = await _run_item_flow(
                    client, rename, RenameItemInput(drive_id, item_id, renamed), RenameItemOutput
                )
                assert labeled.item.name == renamed
                moved = await _run_item_flow(
                    client, move, MoveItemInput(drive_id, item_id, "archive-folder"), MoveItemOutput
                )
                assert moved.item.parent_folder_id == "archive-folder"
                removed = await _run_item_flow(
                    client, remove, DeleteItemInput(drive_id, item_id), DeleteItemOutput
                )
                assert removed.item_id == item_id
                assert calls == ["read", "copy", "read", "copy", "rename", "move", "delete"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


async def _run_item_flow(
    client: dex.AsyncClient, flow: dex.Flow[_Input], input: _Input, output_type: type[_Output]
) -> _Output:
    flow_id = f"onedrive-items-python-{uuid4().hex}"
    await client.start_flow(flow, flow_id, input)
    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
    return result.single_output(output_type)
