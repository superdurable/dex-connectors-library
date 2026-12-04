# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the PagerDuty operation Flows through a local Dex stack."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.pagerduty import (
    Client,
    Config,
    CreateIncidentInput,
    CreateIncidentNoteInput,
    Credentials,
    GetLogEntryInput,
    GetUserInput,
    Incident,
    IncidentNote,
    IncidentNotes,
    ListIncidentNotesInput,
    ListLogEntriesInput,
    LogEntry,
    LogEntryPage,
    UpdateIncidentInput,
    User,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateIncidentFlow,
    CreateIncidentNoteFlow,
    GetLogEntryFlow,
    GetUserFlow,
    ListIncidentNotesFlow,
    ListLogEntriesFlow,
    UpdateIncidentFlow,
)


async def test_pagerduty_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/pagerduty/scenarios.json"
    operations = {
        "listLogEntries",
        "createIncidentNote",
        "listIncidentNotes",
        "getLogEntry",
        "updateIncident",
        "createIncident",
        "getUser",
    }
    cases = {
        "PagerDuty" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in operations and case["name"] == case["operation"] + "-success"
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    incident_keys = []

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = replies[(request.method, request.url.path)]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        body = json.loads(request.content) if request.content else None
        if request.method == "POST" and request.url.path == "/incidents":
            incident_key = body["incident"]["incident_key"]
            assert UUID(incident_key)
            incident_keys.append(incident_key)
            body["incident"]["incident_key"] = exchange["requestBody"]["incident"]["incident_key"]
        assert body == exchange.get("requestBody")
        if len(incident_keys) == 1 and request.method == "POST" and request.url.path == "/incidents":
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("pagerduty", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-secret-token"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListIncidentNotesFlow(connection), ListIncidentNotesInput, IncidentNotes),
            (ListLogEntriesFlow(connection), ListLogEntriesInput, LogEntryPage),
            (GetLogEntryFlow(connection), GetLogEntryInput, LogEntry),
            (GetUserFlow(connection), GetUserInput, User),
            (UpdateIncidentFlow(connection), UpdateIncidentInput, Incident),
            (CreateIncidentFlow(connection), CreateIncidentInput, Incident),
            (CreateIncidentNoteFlow(connection), CreateIncidentNoteInput, IncidentNote),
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
                    flow_id = f"pagerduty-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert len(incident_keys) == 2 and incident_keys[0] == incident_keys[1]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
