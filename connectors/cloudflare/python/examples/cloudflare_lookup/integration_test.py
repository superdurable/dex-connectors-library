# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Cloudflare DNS and cache Flows through a local Dex stack."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.cloudflare import (
    CachePurge,
    Client,
    Config,
    CreateDNSRecordInput,
    Credentials,
    DeletedDNSRecord,
    DeleteDNSRecordInput,
    DNSRecord,
    DNSRecordsPage,
    GetDNSRecordInput,
    ListDNSRecordsInput,
    PurgeEntireCacheInput,
    UpdateDNSRecordInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateDNSRecordFlow,
    DeleteDNSRecordFlow,
    GetDNSRecordFlow,
    ListDNSRecordsFlow,
    PurgeEntireCacheFlow,
    UpdateDNSRecordFlow,
)


async def test_cloudflare_operation_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/cloudflare/scenarios.json"
    branches = {
        "createDNSRecord": "created",
        "purgeEntireCache": "purged",
        "listDNSRecords": "listed",
        "getDNSRecord": "found",
        "updateDNSRecord": "updated",
        "deleteDNSRecord": "deleted",
    }
    cases = {
        "Cloudflare" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in branches
        and case["name"] == case["operation"] + "-" + branches[case["operation"]]
    }
    replies = {
        (case["exchanges"][0]["method"], case["exchanges"][0]["path"]): case["exchanges"][0]
        for case in cases.values()
    }
    create_requests = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal create_requests
        assert request.headers["Authorization"] == "Bearer synthetic-api-key"
        exchange = replies[(request.method, request.url.path)]
        body = json.loads(request.content) if request.content else None
        assert dict(request.url.params) == {
            key: values[0] for key, values in exchange.get("query", {}).items()
        }
        assert body == exchange.get("requestBody")
        assert ("Content-Type" in request.headers) == (body is not None)
        if request.method == "POST" and request.url.path.endswith("/dns_records"):
            create_requests += 1
            if create_requests == 1:
                return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("cloudflare", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (CreateDNSRecordFlow(connection), CreateDNSRecordInput, DNSRecord),
            (PurgeEntireCacheFlow(connection), PurgeEntireCacheInput, CachePurge),
            (ListDNSRecordsFlow(connection), ListDNSRecordsInput, DNSRecordsPage),
            (GetDNSRecordFlow(connection), GetDNSRecordInput, DNSRecord),
            (UpdateDNSRecordFlow(connection), UpdateDNSRecordInput, DNSRecord),
            (DeleteDNSRecordFlow(connection), DeleteDNSRecordInput, DeletedDNSRecord),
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
                    flow_id = f"cloudflare-python-{uuid4().hex}"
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
