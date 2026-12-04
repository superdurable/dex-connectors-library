# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Pinecone vector operation Flows through a local Dex stack."""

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

from dex_connectors.pinecone import (
    ClearNamespaceInput,
    Client,
    Config,
    Credentials,
    DeleteVectorsInput,
    DescribeIndexStatsInput,
    FetchedVectors,
    FetchVectorsInput,
    IndexStats,
    ListVectorIDsInput,
    UpdateVectorInput,
    VectorAction,
    VectorIDPage,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    ClearNamespaceFlow,
    DeleteVectorsFlow,
    DescribeIndexStatsFlow,
    FetchVectorsFlow,
    ListVectorIDsFlow,
    UpdateVectorFlow,
)


async def test_pinecone_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/pinecone/scenarios.json"
    operations = {
        "fetchVectors",
        "clearNamespace",
        "describeIndexStats",
        "deleteVectors",
        "updateVector",
        "listVectorIDs",
    }
    cases = {
        "Pinecone" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in operations and case["name"] == case["operation"] + "-success"
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        clears_namespace = exchange.get("requestBody", {}).get("deleteAll", False)
        replies[(exchange["method"], exchange["path"], clears_namespace)] = exchange
    updates = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal updates
        assert request.headers["Api-Key"] == "synthetic-api-key"
        assert request.headers["X-Pinecone-Api-Version"] == "2025-04"
        body = json.loads(request.content) if request.content else None
        clears_namespace = bool(body and body.get("deleteAll"))
        exchange = replies[(request.method, request.url.path, clears_namespace)]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        assert body == exchange.get("requestBody")
        assert ("Content-Type" in request.headers) == (body is not None)
        if request.url.path == "/vectors/update":
            updates += 1
            if updates == 1:
                return httpx.Response(500)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("pinecone", CONNECTION_NAME)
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
            (FetchVectorsFlow(connection), FetchVectorsInput, FetchedVectors),
            (ListVectorIDsFlow(connection), ListVectorIDsInput, VectorIDPage),
            (DescribeIndexStatsFlow(connection), DescribeIndexStatsInput, IndexStats),
            (UpdateVectorFlow(connection), UpdateVectorInput, VectorAction),
            (DeleteVectorsFlow(connection), DeleteVectorsInput, VectorAction),
            (ClearNamespaceFlow(connection), ClearNamespaceInput, VectorAction),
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
                    flow_id = f"pinecone-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert updates == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
