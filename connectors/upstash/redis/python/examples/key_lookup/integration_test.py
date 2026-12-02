# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Upstash Redis Python Flow."""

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

from dex_connectors.upstash_redis import (
    Client,
    Config,
    Credentials,
    DatabaseInfo,
    DeleteKeyInput,
    GetInfoInput,
    GetKeyInput,
    GetListLengthInput,
    KeyDeletion,
    KeyList,
    KeyLookup,
    KeyWrite,
    ListKeysInput,
    ListLength,
    ListPush,
    MessagePublication,
    PublishMessageInput,
    PushListItemInput,
    SetKeyInput,
    new_connection,
)

from .flow import CONNECTION_NAME, KeyLookupFlow
from .operations import (
    DeleteKeyFlow,
    GetInfoFlow,
    GetListLengthFlow,
    ListKeysFlow,
    PublishMessageFlow,
    PushListItemFlow,
    SetKeyFlow,
)


@pytest.mark.asyncio
async def test_key_lookup_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={"result": "example"})

    reference = ConnectionRef("upstash-redis", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-redis-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = KeyLookupFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"redis-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetKeyInput(key="sample:key"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(KeyLookup).value == "example"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_upstash_redis_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/upstash/redis/scenarios.json"
    branches = {
        "setKey": "set",
        "deleteKey": "deleted",
        "listKeys": "listed",
        "getListLength": "found",
        "getInfo": "found",
        "pushListItem": "pushed",
        "publishMessage": "published",
    }
    cases = {
        "UpstashRedis" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == f"{case['operation']}-{branches.get(case['operation'])}"
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["requestBody"][0]] = exchange
    received = []

    def answer(request: httpx.Request) -> httpx.Response:
        args = json.loads(request.content)
        command = args[0]
        exchange = replies[command]
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert args == exchange["requestBody"]
        received.append(command)
        if command == "LPUSH" and received.count("LPUSH") == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("upstash-redis", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-redis-token"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (SetKeyFlow(connection), SetKeyInput, KeyWrite),
            (DeleteKeyFlow(connection), DeleteKeyInput, KeyDeletion),
            (ListKeysFlow(connection), ListKeysInput, KeyList),
            (GetListLengthFlow(connection), GetListLengthInput, ListLength),
            (GetInfoFlow(connection), GetInfoInput, DatabaseInfo),
            (PushListItemFlow(connection), PushListItemInput, ListPush),
            (PublishMessageFlow(connection), PublishMessageInput, MessagePublication),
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
                    flow_id = f"upstash-redis-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, "LPUSH"])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
