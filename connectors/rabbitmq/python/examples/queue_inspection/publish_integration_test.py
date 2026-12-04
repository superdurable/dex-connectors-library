# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the RabbitMQ Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.rabbitmq import (
    Client,
    Config,
    Credentials,
    PublishedMessage,
    new_connection,
)

from .publish_flow import CONNECTION_NAME, PublishMessageFlow, PublishRequest


@pytest.mark.asyncio
@pytest.mark.parametrize("uncertain", [False, True], ids=["retry-then-published", "send-cap"])
async def test_publish_across_attempts(tmp_path: Path, uncertain: bool) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "POST"
        assert request.url.raw_path == b"/api/exchanges/%2F//publish"
        if uncertain:
            return httpx.Response(500)
        assert request.headers["Authorization"] == "Basic b2JzZXJ2ZXI6c2FtcGxlLXBhc3N3b3Jk"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={"routed": True})

    reference = ConnectionRef("rabbitmq", CONNECTION_NAME)
    credentials = Credentials("observer", SecretString("sample-password"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(management_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = PublishMessageFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"rabbitmq-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, PublishRequest("/", "", "work", "hello"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                if uncertain:
                    assert result.status == dex.FlowStatus.FAILED, result.error_message
                    assert "uncertain" in result.error_message
                else:
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(PublishedMessage) == PublishedMessage(True)
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
