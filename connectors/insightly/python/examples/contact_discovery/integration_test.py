# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Insightly Python Flow."""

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

from dex_connectors.insightly import (
    Client,
    Config,
    ContactsPage,
    CreateRecordInput,
    Credentials,
    DeletedRecord,
    DeleteRecordInput,
    GetRecordInput,
    ListContactsInput,
    ListRecordsInput,
    Record,
    RecordsPage,
    SearchRecordsInput,
    UpdateRecordInput,
    new_connection,
)

from .flow import CONNECTION_NAME, ContactDiscoveryFlow
from .operations import (
    CreateRecordFlow,
    DeleteRecordFlow,
    GetRecordFlow,
    ListRecordsFlow,
    SearchRecordsFlow,
    UpdateRecordFlow,
)


@pytest.mark.asyncio
async def test_contact_discovery_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Basic c3ludGhldGljLWFwaS1rZXk6"
        assert request.url.path == "/v3.1/Contacts"
        assert request.url.query == b"skip=0&top=20"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json=[
                {
                    "CONTACT_ID": 45678,
                    "FIRST_NAME": "Ada",
                    "LAST_NAME": "Lovelace",
                    "EMAIL_ADDRESS": "ada@example.com",
                }
            ],
        )

    reference = ConnectionRef("insightly", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v3.1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ContactDiscoveryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"insightly-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListContactsInput(top=20, skip=0))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ContactsPage).contacts[0].id == 45678
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_insightly_record_flows(tmp_path: Path) -> None:
    """Run every record Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/insightly/scenarios.json"
    operations = {"listRecords", "getRecord", "searchRecords", "createRecord", "updateRecord", "deleteRecord"}
    cases = {
        "Insightly" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in operations and case["name"] == case["operation"] + "-success"
    }
    replies = {
        (case["exchanges"][0]["method"], case["exchanges"][0]["path"]): case["exchanges"][0]
        for case in cases.values()
    }
    create_sends = record_reads = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal create_sends, record_reads
        assert request.headers["Authorization"] == "Basic c3ludGhldGljLWFwaS1rZXk6"
        exchange = replies[(request.method, request.url.path.removeprefix("/v3.1"))]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        if request.method in ("POST", "PUT"):
            assert request.headers["Content-Type"] == "application/json"
            assert json.loads(request.content) == exchange["requestBody"]
        if request.method == "POST":
            create_sends += 1
            if create_sends == 1:
                return httpx.Response(503)
        if (
            request.method == "GET"
            and exchange["path"] == cases["InsightlyGetRecordPython"]["exchanges"][0]["path"]
        ):
            record_reads += 1
            if record_reads == 1:
                reflected = {**json.loads(exchange["body"]), "CUSTOMFIELDS": ["synthetic-api-key"]}
                return httpx.Response(200, json=reflected)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("insightly", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v3.1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListRecordsFlow(connection), ListRecordsInput, RecordsPage),
            (GetRecordFlow(connection), GetRecordInput, Record),
            (SearchRecordsFlow(connection), SearchRecordsInput, RecordsPage),
            (CreateRecordFlow(connection), CreateRecordInput, Record),
            (UpdateRecordFlow(connection), UpdateRecordInput, Record),
            (DeleteRecordFlow(connection), DeleteRecordInput, DeletedRecord),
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
                    flow_id = f"insightly-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert create_sends == record_reads == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
