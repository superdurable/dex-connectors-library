# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Box file and folder operations through a real Dex Worker."""

import asyncio
import json
import os
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.box import (
    BoxFile,
    BoxFolder,
    BoxItemPage,
    Client,
    Config,
    CopyBoxFileInput,
    CopyBoxFolderInput,
    CreateBoxFileInput,
    CreateBoxFolderInput,
    CreatedBoxFile,
    CreatedBoxItem,
    Credentials,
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
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CopyFileFlow,
    CopyFolderFlow,
    CreateFileFlow,
    CreateFolderFlow,
    DeleteFileFlow,
    DeleteFolderFlow,
    GetFileFlow,
    GetFolderFlow,
    ListFolderItemsFlow,
    SearchFilesFlow,
    SearchFoldersFlow,
    ShareFileFlow,
    ShareFolderFlow,
    UpdateFileFlow,
    UpdateFolderFlow,
)

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_box_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Box creation through Dex."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/box/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("box", CONNECTION_NAME)
    credentials = Credentials(
        "client-id", SecretString("client-secret"), SecretString("test-token"), SecretString("refresh-token")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345", upload_base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create_file = CreateFileFlow(connection)
        copy_folder = CopyFolderFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (CreateFolderFlow(connection), CreateBoxFolderInput, CreatedBoxItem, "createFolder-success"),
            (CopyFileFlow(connection), CopyBoxFileInput, CreatedBoxItem, "copyFile-success"),
            (copy_folder, CopyBoxFolderInput, CreatedBoxItem, "copyFolder-success"),
            (UpdateFileFlow(connection), UpdateBoxFileInput, UpdatedBoxItem, "updateFile-success"),
            (UpdateFolderFlow(connection), UpdateBoxFolderInput, UpdatedBoxItem, "updateFolder-success"),
            (ShareFileFlow(connection), ShareBoxFileInput, UpdatedBoxItem, "shareFile-success"),
            (ShareFolderFlow(connection), ShareBoxFolderInput, UpdatedBoxItem, "shareFolder-success"),
            (create_file, CreateBoxFileInput, CreatedBoxFile, "createFile-success"),
            (GetFileFlow(connection), GetFileInput, BoxFile, "getFile-success"),
            (GetFolderFlow(connection), GetFolderInput, BoxFolder, "getFolder-success"),
            (ListFolderItemsFlow(connection), ListFolderItemsInput, BoxItemPage, "listFolderItems-success"),
            (SearchFilesFlow(connection), SearchFilesInput, BoxItemPage, "searchFiles-success"),
            (SearchFoldersFlow(connection), SearchFoldersInput, BoxItemPage, "searchFolders-success"),
            (DeleteFileFlow(connection), DeleteFileInput, DeletedBoxItem, "deleteFile-success"),
            (DeleteFolderFlow(connection), DeleteFolderInput, DeletedBoxItem, "deleteFolder-success"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, name in flows:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"box-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    recorder.assert_complete()
                for flow, input_type, case_name in (
                    (create_file, CreateBoxFileInput, "createFile-uncertain"),
                    (copy_folder, CopyBoxFolderInput, "copyFolder-uncertain"),
                ):
                    case = scenarios[case_name]
                    if case_name == "createFile-uncertain":
                        upload = scenarios["createFile-success"]["exchanges"][0]["body"]
                        case = {
                            **case,
                            "exchanges": [*case["exchanges"][:-1], {**case["exchanges"][-1], "body": upload}],
                        }
                    recorder = ExchangeRecorder(case, case["callId"])
                    request = codecs.resolve(input_type).decode(
                        dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    )
                    flow_id = f"box-{case_name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, request)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.FAILED
                    assert result.error_message and "uncertain" in result.error_message.lower()
                    recorder.assert_complete()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
