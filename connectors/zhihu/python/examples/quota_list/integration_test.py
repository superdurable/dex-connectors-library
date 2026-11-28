# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify zhihu retry through a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.zhihu import (
    Client,
    Config,
    Credentials,
    ListQuotasInput,
    Quota,
    QuotaPage,
    new_connection,
)

from .flow import CONNECTION_NAME, ListQuotasFlow


@pytest.mark.asyncio
async def test_provider_query_retries_503(tmp_path: Path) -> None:
    """Persist the complete quota page after one provider availability retry."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        assert request.method == "GET"
        assert request.url.path == "/api/v1/quota"
        assert request.headers["Authorization"] == "Bearer private-test-key"
        assert request.headers["X-Request-Timestamp"].isdigit()
        return httpx.Response(
            200,
            json={
                "code": 0,
                "data": [
                    {
                        "apiid": "knowledge",
                        "apiname": "Knowledge Base",
                        "totalquota": (1 << 63) - 1,
                        "totalused": 12,
                        "remainingquota": 488,
                    }
                ],
            },
        )

    reference = ConnectionRef("zhihu", CONNECTION_NAME)
    credentials = Credentials(SecretString("private-test-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="https://zhihu.example"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ListQuotasFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"zhihu-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListQuotasInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(QuotaPage)
                assert output == QuotaPage((Quota("knowledge", "Knowledge Base", (1 << 63) - 1, 12, 488),))
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
