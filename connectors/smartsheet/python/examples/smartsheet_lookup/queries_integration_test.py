# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Smartsheet reads through a real Dex Worker."""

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
    Client,
    ColumnPage,
    ColumnSummary,
    Config,
    Credentials,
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
    new_connection,
)

from . import operations
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_smartsheet_query_flows(tmp_path: Path) -> None:
    """Verify every added read through a real Dex Worker."""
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
        get_row = operations.GetRowFlow(connection)
        list_workspaces = operations.ListWorkspacesFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (get_row, GetRowInput, SheetRow, "getRow-found"),
            (operations.ListColumnsFlow(connection), ListColumnsInput, ColumnPage, "listColumns-listed"),
            (operations.GetColumnFlow(connection), GetColumnInput, ColumnSummary, "getColumn-found"),
            (operations.GetFolderFlow(connection), GetFolderInput, FolderSummary, "getFolder-found"),
            (list_workspaces, ListWorkspacesInput, WorkspacePage, "listWorkspaces-listed"),
            (
                operations.GetWorkspaceFlow(connection),
                GetWorkspaceInput,
                WorkspaceSummary,
                "getWorkspace-found",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.extend(
            (
                (get_row, GetRowInput, SheetRow, "getRow-exact-cell-value"),
                (list_workspaces, ListWorkspacesInput, WorkspacePage, "listWorkspaces-escaped-continuation"),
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
        finally:
            await worker.stop()
            await worker_task
            cache.close()
