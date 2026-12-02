# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex verification for the OpenAI resource Flows."""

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

from dex_connectors.openai import (
    Client,
    Config,
    Conversation,
    ConversationIDRequest,
    CreateConversationRequest,
    Credentials,
    DeletedResponse,
    DeleteResponseRequest,
    FileIDRequest,
    FilePage,
    ListFilesRequest,
    UpdateConversationRequest,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateConversationFlow,
    DeleteConversationFlow,
    DeleteFileFlow,
    DeleteResponseFlow,
    ListFilesFlow,
    RetrieveConversationFlow,
    UpdateConversationFlow,
)


async def test_openai_resource_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/openai/scenarios.json"
    samples = {
        "deleteResponse": "delete-deleted",
        "createConversation": "createConversation-success",
        "retrieveConversation": "retrieveConversation-success",
        "updateConversation": "updateConversation-success",
        "deleteConversation": "deleteConversation-success",
        "listFiles": "listFiles-success",
        "deleteFile": "deleteFile-success",
    }
    cases = {
        "OpenAI" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == samples.get(case["operation"])
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    received = []
    retry_target = ("POST", "/conversations")

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path.removeprefix("/v1"))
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

    reference = ConnectionRef("openai", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-secret-key"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345/v1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (DeleteResponseFlow(connection), DeleteResponseRequest, DeletedResponse),
            (CreateConversationFlow(connection), CreateConversationRequest, Conversation),
            (RetrieveConversationFlow(connection), ConversationIDRequest, Conversation),
            (UpdateConversationFlow(connection), UpdateConversationRequest, Conversation),
            (DeleteConversationFlow(connection), ConversationIDRequest, DeletedResponse),
            (ListFilesFlow(connection), ListFilesRequest, FilePage),
            (DeleteFileFlow(connection), FileIDRequest, DeletedResponse),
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
                    flow_id = f"openai-python-{uuid4().hex}"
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
