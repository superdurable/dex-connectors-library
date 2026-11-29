# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Polyv Python Flow."""

import asyncio
import hashlib
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.polyv import (
    Client,
    Config,
    Credentials,
    ListChannelsInput,
    ListChannelsOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, ChannelCatalogFlow


@pytest.mark.asyncio
async def test_channel_catalog_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        params = request.url.params
        assert request.method == "GET"
        assert request.url.host == "api.polyv.net"
        assert request.url.path == "/live/v3/user/channels"
        expected = f"987654321appIdtestappidtimestamp{params['timestamp']}987654321".encode()
        assert params["sign"] == hashlib.md5(expected).hexdigest().upper()
        if len(requests) == 3:
            return httpx.Response(200, json={"code": 200, "data": {"channels": ["11987654321"]}})
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "code": 200,
                "data": {"channels": [9007199254740993, "00017"]},
            },
        )

    reference = ConnectionRef("polyv", CONNECTION_NAME)
    credentials = Credentials("testappid", SecretString("987654321"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(), StaticCredentialProvider({reference: credentials}), http_client)
        connection = new_connection(provider, reference)
        flow = ChannelCatalogFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"polyv-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListChannelsInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ListChannelsOutput).channel_ids == ("9007199254740993", "00017")
                assert len(requests) == 2

                rejected_id = f"polyv-reflected-{uuid4().hex}"
                await client.start_flow(flow, rejected_id, ListChannelsInput())
                rejected = await client.wait_for_flow(rejected_id, timedelta(seconds=25))
                assert rejected.status == dex.FlowStatus.FAILED
                assert rejected.error_message is not None
                assert "defect" in rejected.error_message
                assert "987654321" not in rejected.error_message
                assert len(requests) == 3
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
