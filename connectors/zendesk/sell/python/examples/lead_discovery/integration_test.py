# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Zendesk Sell Python Flow."""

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

from dex_connectors.zendesk_sell import (
    Client,
    Config,
    CreateLeadInput,
    CreateRecordInput,
    Credentials,
    DeleteLeadInput,
    DeleteLeadOutput,
    DeleteRecordInput,
    DeleteRecordOutput,
    GetRecordInput,
    LeadMetadata,
    LeadsPage,
    ListLeadsInput,
    ListRecordsInput,
    RecordsPage,
    SellRecord,
    UpdateLeadInput,
    UpdateRecordInput,
    new_connection,
)

from .flow import CONNECTION_NAME, LeadDiscoveryFlow
from .operations import (
    CreateLeadFlow,
    CreateRecordFlow,
    DeleteLeadFlow,
    DeleteRecordFlow,
    GetRecordFlow,
    ListRecordsFlow,
    UpdateLeadFlow,
    UpdateRecordFlow,
)


@pytest.mark.asyncio
async def test_lead_discovery_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-api-key"
        assert request.url.path == "/v2/leads"
        assert request.url.query == b"page=1&per_page=20"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "items": [
                    {
                        "data": {
                            "id": 144,
                            "first_name": "Ada",
                            "last_name": "Lovelace",
                            "email": "ada@example.com",
                            "organization_name": "Example Co",
                        }
                    }
                ]
            },
        )

    reference = ConnectionRef("zendesk-sell", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v2"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = LeadDiscoveryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"zendesk-sell-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListLeadsInput(page=1, per_page=20))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(LeadsPage).leads[0].id == 144
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_zendesk_sell_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/zendesk/sell/scenarios.json"
    samples = {
        "listRecords": "listRecords-contacts",
        "getRecord": "getRecord-contacts",
        "createRecord": "createRecord-contacts",
        "updateRecord": "updateRecord-contacts",
        "deleteRecord": "deleteRecord-contacts",
        "createLead": "createLead-success",
        "updateLead": "updateLead-success",
        "deleteLead": "deleteLead-success",
    }
    cases = {
        "ZendeskSell" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == samples.get(case["operation"])
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    received = []
    retry_target = ("POST", "/contacts")

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path.removeprefix("/v2"))
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        body = json.loads(request.content) if request.content else None
        assert body == exchange.get("requestBody")
        received.append(target)
        if target == retry_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("zendesk-sell", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-token"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v2"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListRecordsFlow(connection), ListRecordsInput, RecordsPage),
            (GetRecordFlow(connection), GetRecordInput, SellRecord),
            (CreateRecordFlow(connection), CreateRecordInput, SellRecord),
            (UpdateRecordFlow(connection), UpdateRecordInput, SellRecord),
            (DeleteRecordFlow(connection), DeleteRecordInput, DeleteRecordOutput),
            (CreateLeadFlow(connection), CreateLeadInput, LeadMetadata),
            (UpdateLeadFlow(connection), UpdateLeadInput, LeadMetadata),
            (DeleteLeadFlow(connection), DeleteLeadInput, DeleteLeadOutput),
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
                    flow_id = f"zendesk-sell-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, retry_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
