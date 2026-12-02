# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the contact Flow through a real Dex Worker and Client."""

import asyncio
import json
import os
import tempfile
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.google_spreadsheet import (
    AppendRowInput,
    ClearedValues,
    ClearValuesInput,
    Client,
    Config,
    CreateSheetInput,
    CreateSpreadsheetInput,
    Credentials,
    DeletedSheet,
    DeletedSpreadsheet,
    DeleteSheetInput,
    DeleteSpreadsheetInput,
    GetSpreadsheetInput,
    RowWriteResult,
    SpreadsheetInfo,
    SpreadsheetTab,
    UpdateRowInput,
    UpsertRowOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, ContactFlow, ContactInput
from .operations import (
    AppendRowFlow,
    ClearValuesFlow,
    CreateSheetFlow,
    CreateSpreadsheetFlow,
    DeleteSheetFlow,
    DeleteSpreadsheetFlow,
    GetSpreadsheetFlow,
    UpdateRowFlow,
)


@pytest.mark.asyncio
async def test_contact_upsert_retries_once_and_fails_conflict_in_real_dex() -> None:
    """Verify durable retry, stable correlation key, and optional-branch failure."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    writes: list[httpx.Request] = []
    show_duplicate = False

    def answer(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            values = [["email", "name", "status"]]
            if show_duplicate:
                values.extend(
                    [
                        ["ada@example.test", "Ada", "active"],
                        ["ada@example.test", "Other", "active"],
                    ]
                )
            return httpx.Response(
                200,
                json={
                    "range": "'Contacts'!A1:C1",
                    "majorDimension": "ROWS",
                    "values": values,
                },
            )
        writes.append(request)
        if len(writes) == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={"updates": {"updatedRange": "'Contacts'!A2:C2"}})

    reference = ConnectionRef("google", CONNECTION_NAME)
    credentials = Credentials(
        "client.apps.googleusercontent.com",
        SecretString("secret"),
        SecretString("inert-token"),
        SecretString("refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as provider_transport:
        client = Client(
            Config(endpoint="http://127.0.0.1/v4"),
            StaticCredentialProvider({reference: credentials}),
            provider_transport,
        )
        connection = new_connection(client, reference)
        flow = ContactFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        with tempfile.TemporaryDirectory(prefix="google-sheets-python-dex-") as temporary_directory:
            cache = dex.open_blob_cache(
                dex.BlobCacheConfig(str(Path(temporary_directory) / "blobs"), 1 << 24)
            )
            try:
                worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
                worker_task = asyncio.create_task(worker.start())
                try:
                    await worker.wait_pull_registered(timeout=15)
                    async with dex.AsyncClient(
                        registry, cache, dex.ClientOptions(server_address=server_address)
                    ) as dex_client:
                        flow_id = f"sheets-python-{uuid4().hex}"
                        await dex_client.start_flow(
                            flow,
                            flow_id,
                            ContactInput("sheet-id", "Contacts", "ada@example.test", "Ada", "active"),
                        )
                        result = await asyncio.wait_for(
                            dex_client.wait_for_flow(flow_id, timedelta(seconds=25)), 35
                        )
                        assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                        output = result.single_output(UpsertRowOutput)
                        assert output.action == "inserted" and output.row_number == 2
                        assert len(writes) == 2
                        assert (
                            writes[0].headers["X-Idempotency-Key"] == writes[1].headers["X-Idempotency-Key"]
                        )
                        assert writes[0].headers["X-Idempotency-Key"]

                        show_duplicate = True
                        conflict_id = f"sheets-python-{uuid4().hex}"
                        await dex_client.start_flow(
                            flow,
                            conflict_id,
                            ContactInput("sheet-id", "Contacts", "ada@example.test", "Ada", "active"),
                        )
                        conflict = await asyncio.wait_for(
                            dex_client.wait_for_flow(conflict_id, timedelta(seconds=20)), 30
                        )
                        assert conflict.status == dex.FlowStatus.FAILED
                        assert "conflict" in (conflict.error_message or "")
                        assert len(writes) == 2
                finally:
                    await worker.stop()
                    await worker_task
            finally:
                cache.close()


async def test_spreadsheet_document_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/google/spreadsheet/scenarios.json"
    samples = {
        "getSpreadsheet": "getSpreadsheet-success",
        "createSpreadsheet": "createSpreadsheet-success",
        "deleteSpreadsheet": "deleteSpreadsheet-success",
        "createSheet": "createSheet-success",
        "deleteSheet": "deleteSheet-success",
        "clearValues": "clearValues-success",
        "appendRow": "appendRow-success",
        "updateRow": "updateRow-success",
    }
    cases = {
        "GoogleSheets" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == samples.get(case["operation"])
    }

    def request_key(method: str, path: str, payload: dict[str, Any] | None) -> tuple[str, str, str]:
        batch_kind = next(iter(payload["requests"][0])) if payload and path.endswith(":batchUpdate") else ""
        return method, path.removeprefix("/v4"), batch_kind

    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[request_key(exchange["method"], exchange["path"], exchange.get("requestBody"))] = exchange
    received = []
    tab_ids = []
    append_target = ("POST", "/spreadsheets/sheet-id/values/'Contacts':append", "")

    def answer(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content) if request.content else None
        target = request_key(request.method, request.url.path, payload)
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            if header == "X-Idempotency-Key":
                key = request.headers[header]
                assert str(UUID(key)) == key
            else:
                assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        body = exchange["body"]
        if target[2] == "addSheet":
            properties = payload["requests"][0]["addSheet"]["properties"]
            tab_id = properties["sheetId"]
            assert type(tab_id) is int and 0 <= tab_id < 1 << 31
            tab_ids.append(tab_id)
            reply = json.loads(body)
            reply["replies"][0]["addSheet"]["properties"]["sheetId"] = tab_id
            body = json.dumps(reply)
            properties["sheetId"] = exchange["requestBody"]["requests"][0]["addSheet"]["properties"][
                "sheetId"
            ]
        assert payload == exchange.get("requestBody")
        received.append(target)
        if target == append_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=body)

    reference = ConnectionRef("google", CONNECTION_NAME)
    credentials = Credentials(
        "fixture.apps.googleusercontent.com",
        SecretString("fixture-client-secret"),
        SecretString("sheets-token"),
        SecretString("fixture-refresh-token"),
    )
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345/v4", drive_base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (GetSpreadsheetFlow(connection), GetSpreadsheetInput, SpreadsheetInfo),
            (CreateSpreadsheetFlow(connection), CreateSpreadsheetInput, SpreadsheetInfo),
            (DeleteSpreadsheetFlow(connection), DeleteSpreadsheetInput, DeletedSpreadsheet),
            (CreateSheetFlow(connection), CreateSheetInput, SpreadsheetTab),
            (DeleteSheetFlow(connection), DeleteSheetInput, DeletedSheet),
            (ClearValuesFlow(connection), ClearValuesInput, ClearedValues),
            (AppendRowFlow(connection), AppendRowInput, RowWriteResult),
            (UpdateRowFlow(connection), UpdateRowInput, RowWriteResult),
        ]
        registry = dex.Registry([flow for flow, _, _ in flows], allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, input_type, output_type in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"google-sheets-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    expected = case["expected"]["output"]
                    if case["operation"] == "createSheet":
                        assert len(tab_ids) == 1
                        expected = {**expected, "sheetId": tab_ids[0]}
                    assert json.loads(encoded.data) == expected
            assert sorted(received) == sorted([*replies, append_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
