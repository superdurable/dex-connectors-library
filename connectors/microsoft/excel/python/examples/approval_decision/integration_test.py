# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification of the checked-in Excel Flow."""

import asyncio
import json
import os
import threading
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import TypeVar
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.microsoft_excel import (
    Client,
    Config,
    CreateWorksheetInput,
    CreateWorksheetOutput,
    Credentials,
    FindTableRowInput,
    FindTableRowOutput,
    ListTableColumnsInput,
    ListTableColumnsOutput,
    ListWorkbooksInput,
    ListWorkbooksOutput,
    ListWorksheetsInput,
    ListWorksheetsOutput,
    new_connection,
)

from .discovery import (
    CreateWorksheetFlow,
    FindTableRowFlow,
    ListTableColumnsFlow,
    ListWorkbooksFlow,
    ListWorksheetsFlow,
)
from .flow import ApprovalDecisionFlow
from .models import CONNECTION_NAME, ApprovalInput, ApprovalOutput


class _ExcelHandler(BaseHTTPRequestHandler):
    requests: list[tuple[str, str]] = []

    def log_message(self, format: str, *args: object) -> None:
        """Suppress HTTP transport details from test output."""

    def do_GET(self) -> None:
        """Serve the two table reads and the summary range read."""
        self._answer()

    def do_PATCH(self) -> None:
        """Accept the absolute summary write."""
        self._answer()

    def do_POST(self) -> None:
        """Accept exactly one decision row append."""
        self._answer()

    def _answer(self) -> None:
        path = self.path.split("?", 1)[0]
        self.requests.append((self.command, path))
        if self.command in ("POST", "PATCH"):
            length = int(self.headers.get("Content-Length", "0"))
            request = json.loads(self.rfile.read(length))
            assert request["values"]
        body: dict[str, object]
        if path.endswith("/columns"):
            body = {
                "value": [
                    {"id": "col-key", "index": 0, "name": "RequestId"},
                    {"id": "col-amount", "index": 1, "name": "Amount"},
                ]
            }
        elif path.endswith("/dataBodyRange") and "/columns/" in path:
            body = {"address": "Decisions!A2:A1", "rowCount": 0, "columnCount": 1, "values": []}
        elif path.endswith("/dataBodyRange"):
            body = {
                "address": "ApprovalPolicy!A2:B2",
                "rowCount": 1,
                "columnCount": 2,
                "values": [["travel", 500]],
            }
        elif self.command == "GET":
            body = {
                "address": "Summary!A1:B1",
                "rowCount": 1,
                "columnCount": 2,
                "values": [["old", 0]],
                "text": [["old", "0"]],
            }
        else:
            body = {"address": "Summary!A1:B1"}
        payload = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


@pytest.mark.asyncio
async def test_real_dex_excel_approval_flow(tmp_path: Path) -> None:
    """Run every Excel operation across a real Dex Worker and Client."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    _ExcelHandler.requests = []
    provider = ThreadingHTTPServer(("127.0.0.1", 0), _ExcelHandler)
    provider_thread = threading.Thread(target=provider.serve_forever, daemon=True)
    provider_thread.start()
    reference = ConnectionRef("microsoft", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(access_token=SecretString("inert-token"))})
    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=False) as http_client:
            connector = Client(
                Config(),
                credentials,
                http_client=http_client,
                local_provider_url=f"http://127.0.0.1:{provider.server_port}",
            )
            flow = ApprovalDecisionFlow(new_connection(connector, reference))
            registry = dex.Registry([flow], allow_async_handlers=True)
            cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 25))
            worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
            client = dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=server_address))
            worker_task = asyncio.create_task(worker.start())
            try:
                await worker.wait_pull_registered(timeout=30)
                flow_id = f"excel-python-approval-{uuid4().hex}"
                await client.start_flow(
                    flow,
                    flow_id,
                    ApprovalInput(
                        "b!driveKey-123_abc",
                        "01BYE5RZ6QN3ZWBTUFOFD3GSPGOHDJD36K",
                        "ApprovalPolicy",
                        "Summary",
                        "A1:B1",
                        "Decisions",
                        "REQ-1",
                        42,
                    ),
                )
                result = await client.wait_for_flow(flow_id, timeout=timedelta(seconds=40))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ApprovalOutput) == ApprovalOutput("REQ-1", True, 1)
                assert [method for method, _ in _ExcelHandler.requests] == [
                    "GET",
                    "GET",
                    "GET",
                    "PATCH",
                    "GET",
                    "GET",
                    "POST",
                ]
            finally:
                await client.close()
                await worker.close()
                await worker_task
                cache.close()
    finally:
        provider.shutdown()
        provider.server_close()
        provider_thread.join(timeout=5)


@pytest.mark.asyncio
async def test_workbook_discovery_and_worksheet_retry_through_dex(tmp_path: Path) -> None:
    """Verify each discovery Flow and the repeated worksheet preflight through Dex."""
    drive_id = "b!driveKey-123_abc"
    workbook_id = "01BYE5RZ6QN3ZWBTUFOFD3GSPGOHDJD36K"
    token = "next+/="
    calls: list[str] = []
    sheet = {"id": "sheet-1", "name": "Audit", "position": 1, "visibility": "Visible"}

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer inert-excel-token"
        path = request.url.path
        calls.append(path.rsplit("/", 1)[-1])
        if path.endswith("/worksheets/add"):
            assert request.method == "POST" and json.loads(request.content) == {"name": "Audit"}
            return httpx.Response(503) if calls.count("add") == 1 else httpx.Response(201, json=sheet)
        assert request.method == "GET"
        if path.endswith("/worksheets/Audit"):
            return httpx.Response(404)
        if path.endswith("/worksheets"):
            return httpx.Response(200, json={"value": [sheet]})
        if path.endswith("/columns"):
            return httpx.Response(200, json={"value": [{"id": "c1", "index": 0, "name": "Amount"}]})
        if path.endswith("/dataBodyRange"):
            return httpx.Response(200, json={"rowCount": 2, "columnCount": 1, "values": [[True], [1]]})
        assert path.endswith("/root/search(q='.xlsx')")
        continue_with = request.url.params.get("$skiptoken")
        if continue_with is not None:
            assert continue_with == token
            return httpx.Response(200, json={"value": []})
        return httpx.Response(
            200,
            json={
                "value": [
                    {
                        "id": workbook_id,
                        "name": "Approvals.xlsx",
                        "file": {},
                        "parentReference": {"driveId": drive_id},
                    }
                ],
                "@odata.nextLink": (
                    "https://graph.microsoft.com/v1.0/drives/b%21driveKey-123_abc"
                    "/root/search(q='.xlsx')?%24skiptoken=next%2B%2F%3D"
                ),
            },
        )

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("microsoft", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(access_token=SecretString("inert-excel-token"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(), credentials, http_client=http_client, local_provider_url="http://127.0.0.1"
        )
        connection = new_connection(provider, reference)
        workbooks = ListWorkbooksFlow(connection)
        worksheets = ListWorksheetsFlow(connection)
        columns = ListTableColumnsFlow(connection)
        lookup = FindTableRowFlow(connection)
        create = CreateWorksheetFlow(connection)
        registry = dex.Registry([workbooks, worksheets, columns, lookup, create], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                first = await _run_discovery_flow(
                    client, workbooks, ListWorkbooksInput(drive_id), ListWorkbooksOutput
                )
                assert first.workbooks[0].id == workbook_id and first.next_page_token == token
                last = await _run_discovery_flow(
                    client,
                    workbooks,
                    ListWorkbooksInput(drive_id, first.next_page_token),
                    ListWorkbooksOutput,
                )
                assert not last.workbooks and not last.next_page_token
                sheets = await _run_discovery_flow(
                    client, worksheets, ListWorksheetsInput(drive_id, workbook_id), ListWorksheetsOutput
                )
                names = await _run_discovery_flow(
                    client,
                    columns,
                    ListTableColumnsInput(drive_id, workbook_id, "Policy"),
                    ListTableColumnsOutput,
                )
                found = await _run_discovery_flow(
                    client,
                    lookup,
                    FindTableRowInput(drive_id, workbook_id, "Policy", "Amount", 1),
                    FindTableRowOutput,
                )
                created = await _run_discovery_flow(
                    client,
                    create,
                    CreateWorksheetInput(drive_id, workbook_id, "Audit"),
                    CreateWorksheetOutput,
                )
                assert sheets.worksheets == (created.worksheet,)
                assert names.columns[0].name == "Amount"
                assert found.row.index == 1 and found.row.values == {"Amount": 1}
                assert calls[-4:] == ["Audit", "add", "Audit", "add"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


async def _run_discovery_flow(
    client: dex.AsyncClient, flow: dex.Flow[_Input], value: _Input, output_type: type[_Output]
) -> _Output:
    flow_id = f"excel-python-discovery-{uuid4().hex}"
    await client.start_flow(flow, flow_id, value)
    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
    return result.single_output(output_type)
