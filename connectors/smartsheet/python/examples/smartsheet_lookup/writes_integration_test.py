# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Smartsheet writes through a real Dex Worker."""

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

from dex_connectors.smartsheet import (
    AddColumnInput,
    AddRowInput,
    Client,
    ColumnSummary,
    Config,
    CreateFolderInFolderInput,
    CreateFolderInWorkspaceInput,
    CreateSheetInFolderInput,
    CreateSheetInWorkspaceInput,
    CreateWorkspaceInput,
    Credentials,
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
    new_connection,
)

from . import write_flows
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_smartsheet_write_flows(tmp_path: Path) -> None:
    """Verify each write and the create send cap through a real Dex Worker."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/smartsheet/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("smartsheet", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-secret-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848/2.0"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        create_workspace = write_flows.CreateWorkspaceFlow(connection)
        delete_column = write_flows.DeleteColumnFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (write_flows.AddRowFlow(connection), AddRowInput, SheetRow, "addRow-added"),
            (write_flows.UpdateRowFlow(connection), UpdateRowInput, SheetRow, "updateRow-updated"),
            (write_flows.DeleteRowFlow(connection), DeleteRowInput, DeleteRowOutput, "deleteRow-deleted"),
            (
                write_flows.CreateSheetInWorkspaceFlow(connection),
                CreateSheetInWorkspaceInput,
                SheetSummary,
                "createSheetInWorkspace-created",
            ),
            (
                write_flows.CreateSheetInFolderFlow(connection),
                CreateSheetInFolderInput,
                SheetSummary,
                "createSheetInFolder-created",
            ),
            (write_flows.UpdateSheetFlow(connection), UpdateSheetInput, SheetSummary, "updateSheet-updated"),
            (
                write_flows.DeleteSheetFlow(connection),
                DeleteSheetInput,
                DeleteSheetOutput,
                "deleteSheet-deleted",
            ),
            (write_flows.AddColumnFlow(connection), AddColumnInput, ColumnSummary, "addColumn-added"),
            (
                write_flows.UpdateColumnFlow(connection),
                UpdateColumnInput,
                ColumnSummary,
                "updateColumn-updated",
            ),
            (delete_column, DeleteColumnInput, DeleteColumnOutput, "deleteColumn-deleted"),
            (
                write_flows.CreateFolderInWorkspaceFlow(connection),
                CreateFolderInWorkspaceInput,
                FolderSummary,
                "createFolderInWorkspace-created",
            ),
            (
                write_flows.CreateFolderInFolderFlow(connection),
                CreateFolderInFolderInput,
                FolderSummary,
                "createFolderInFolder-created",
            ),
            (
                write_flows.UpdateFolderFlow(connection),
                UpdateFolderInput,
                FolderSummary,
                "updateFolder-updated",
            ),
            (
                write_flows.DeleteFolderFlow(connection),
                DeleteFolderInput,
                DeleteFolderOutput,
                "deleteFolder-deleted",
            ),
            (create_workspace, CreateWorkspaceInput, WorkspaceSummary, "createWorkspace-created"),
            (
                write_flows.UpdateWorkspaceFlow(connection),
                UpdateWorkspaceInput,
                WorkspaceSummary,
                "updateWorkspace-updated",
            ),
            (
                write_flows.DeleteWorkspaceFlow(connection),
                DeleteWorkspaceInput,
                DeleteWorkspaceOutput,
                "deleteWorkspace-deleted",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.extend(
            (
                (delete_column, DeleteColumnInput, DeleteColumnOutput, "deleteColumn-retry-confirmed-absent"),
                (create_workspace, CreateWorkspaceInput, WorkspaceSummary, "createWorkspace-retry-503"),
            )
        )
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
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"smartsheet-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                capped = scenarios["createWorkspace-send-cap"]
                recorder = ExchangeRecorder(capped, capped["callId"], "")
                request = codecs.resolve(CreateWorkspaceInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(capped["input"]))
                )
                flow_id = f"smartsheet-python-create-cap-{uuid4().hex}"
                await client.start_flow(create_workspace, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
