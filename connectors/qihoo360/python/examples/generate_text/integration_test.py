# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client retry test for Qihoo360 generateText."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.qihoo360 import (
    Client,
    Config,
    Credentials,
    GenerateTextOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, GenerateTextFlow, GenerationRequest


@pytest.mark.asyncio
async def test_generate_text_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    response_body = (
        '{"id":"chat-1","model":"360zhinao/360zhinao-pro","choices":'
        '[{"message":{"role":"assistant","content":"world"},"finish_reason":"stop"}],'
        '"usage":{"prompt_tokens":null,"total_tokens":5}}'
    )

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(503) if len(requests) == 1 else httpx.Response(200, text=response_body)

    reference = ConnectionRef("qihoo360", CONNECTION_NAME)
    credentials = Credentials(SecretString("REDACTED_QIHOO360_API_KEY"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider_client = Client(
            Config(),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider_client, reference)
        flow = GenerateTextFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"qihoo360-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GenerationRequest(prompt="hello", maxOutputTokens=64))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(GenerateTextOutput)
                assert output.text == "world"
                assert output.usage.prompt_tokens == 0
                assert output.usage.completion_tokens == 0
                assert output.usage.total_tokens == 5
                assert [json.loads(request.content)["max_tokens"] for request in requests] == [64, 64]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
