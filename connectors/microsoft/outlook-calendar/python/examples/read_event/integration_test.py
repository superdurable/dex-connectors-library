# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the checked-in example."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.microsoft_outlook_calendar import (
    Calendar,
    Client,
    Config,
    CreateCalendarInput,
    Credentials,
    DeleteCalendarInput,
    DeleteCalendarOutput,
    DeleteEventInput,
    DeleteEventOutput,
    Event,
    GetCalendarInput,
    GetEventInput,
    ListCalendarsInput,
    ListCalendarsOutput,
    UpdateCalendarInput,
    new_connection,
)

from .flow import CONNECTION_NAME, ReadOutlookEventFlow
from .operations import (
    CreateCalendarFlow,
    DeleteCalendarFlow,
    DeleteEventFlow,
    GetCalendarFlow,
    ListCalendarsFlow,
    UpdateCalendarFlow,
)


async def _run_one_flow(tmp_path: Path, response: httpx.Response) -> dex.FlowResult:
    reference = ConnectionRef("microsoft", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(auth_method_id="microsoft-oauth", access_token=SecretString("inert-access"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(lambda _request: response)) as http_client:
        connector_client = Client(
            Config(), credentials, http_client, local_provider_url="http://127.0.0.1:12345"
        )
        flow = ReadOutlookEventFlow(new_connection(connector_client, reference))
        blob_cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 64 * 1024 * 1024))
        registry = dex.Registry([flow], allow_async_handlers=True)
        address = os.environ.get("DEX_SERVER_ADDRESS", "localhost:40720")
        worker = dex.AsyncWorker(registry, blob_cache, dex.WorkerOptions(server_address=address))
        client = dex.AsyncClient(registry, blob_cache, dex.ClientOptions(server_address=address))
        task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            flow_id = "outlook-read-" + uuid4().hex
            await client.start_flow(flow, flow_id, GetEventInput(event_id="event-1"))
            return await client.wait_for_flow(flow_id, timeout=timedelta(seconds=40))
        finally:
            await client.close()
            await worker.close()
            await task
            blob_cache.close()


@pytest.mark.asyncio
async def test_real_dex_read_completes(tmp_path: Path) -> None:
    """Dex executes the generated Query Step and returns the Graph event."""
    result = await _run_one_flow(
        tmp_path,
        httpx.Response(
            200,
            json={
                "id": "event-1",
                "subject": "Planning",
                "showAs": "busy",
                "start": {"dateTime": "2026-02-24T17:00:00", "timeZone": "UTC"},
                "end": {"dateTime": "2026-02-24T18:00:00", "timeZone": "UTC"},
            },
        ),
    )
    assert result.status == dex.FlowStatus.COMPLETED
    assert result.single_output(Event).id == "event-1"


@pytest.mark.asyncio
async def test_real_dex_unwired_not_found_fails(tmp_path: Path) -> None:
    """An unwired optional notFound branch fails the real Dex Flow."""
    result = await _run_one_flow(tmp_path, httpx.Response(404, json={}))
    assert result.status == dex.FlowStatus.FAILED
    assert result.error_message is not None
    assert "notFound" in result.error_message


@pytest.mark.asyncio
async def test_outlook_calendar_operations(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/microsoft/outlook-calendar/scenarios.json"
    operations = {
        "createCalendar",
        "deleteEvent",
        "getCalendar",
        "deleteCalendar",
        "listCalendars",
        "updateCalendar",
    }
    cases = {
        "OutlookCalendar" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in operations and case["name"] == case["operation"] + "-success"
    }
    replies = {
        (case["exchanges"][0]["method"], case["exchanges"][0]["path"]): case["exchanges"][0]
        for case in cases.values()
    }
    create_requests = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal create_requests
        assert request.headers["Authorization"] == "Bearer synthetic-api-key"
        exchange = replies[(request.method, request.url.path.removeprefix("/v1.0"))]
        body = json.loads(request.content) if request.content else None
        assert dict(request.url.params) == {
            key: values[0] for key, values in exchange.get("query", {}).items()
        }
        assert body == exchange.get("requestBody")
        assert ("Content-Type" in request.headers) == (body is not None)
        if request.method == "POST" and request.url.path.endswith("/calendars"):
            create_requests += 1
            if create_requests == 1:
                return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("microsoft", CONNECTION_NAME)
    credentials = Credentials(
        auth_method_id="microsoft-oauth", access_token=SecretString("synthetic-api-key")
    )
    address = os.environ["DEX_SERVER_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(),
            StaticCredentialProvider({reference: credentials}),
            http_client,
            local_provider_url="http://127.0.0.1:12345",
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListCalendarsFlow(connection), ListCalendarsInput, ListCalendarsOutput),
            (GetCalendarFlow(connection), GetCalendarInput, Calendar),
            (CreateCalendarFlow(connection), CreateCalendarInput, Calendar),
            (UpdateCalendarFlow(connection), UpdateCalendarInput, Calendar),
            (DeleteCalendarFlow(connection), DeleteCalendarInput, DeleteCalendarOutput),
            (DeleteEventFlow(connection), DeleteEventInput, DeleteEventOutput),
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
                    flow_id = f"outlook-calendar-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert create_requests == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
