# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise Shoplazza retry and persistence through a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import dex_connectors.sdk as sdk
import httpx
import pytest

import dex_connectors.shoplazza as connector

from .flow import CONNECTION_NAME, ProviderQueryFlow

SUCCESS_BODY = (
    '{"code":"0","message":"","data":{"id":9223372036854775807,"name":"Sample Shop","do'
    'main":"sample.example","currency":"USD","email":"secret@example.c'
    'om","address1":"secret"}}'
)


@pytest.mark.asyncio
async def test_provider_query_retries_503(tmp_path: Path) -> None:
    """Complete and persist the Query after a provider retry."""
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/openapi/2027-01/shop"
        if len(requests) == 1:
            return httpx.Response(503)
        if len(requests) == 3:
            return httpx.Response(
                200, content=SUCCESS_BODY.replace("Sample Shop", "echo-test-shoplazza-token").encode()
            )
        return httpx.Response(200, content=SUCCESS_BODY.encode("utf-8"))

    reference = sdk.ConnectionRef("shoplazza", CONNECTION_NAME)
    credentials = connector.Credentials(sdk.SecretString("test-shoplazza-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = connector.Client(
            connector.Config(shop_domain="sample.myshoplaza.com"),
            sdk.StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = connector.new_connection(provider, reference)
        flow = ProviderQueryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(
            registry, cache, dex.WorkerOptions(server_address=os.environ["DEX_FLOW_SERVICE_ADDRESS"])
        )
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=os.environ["DEX_FLOW_SERVICE_ADDRESS"])
            ) as client:
                flow_id = f"shoplazza-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, connector.GetShopInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(connector.GetShopOutput)
                assert output.id == 9223372036854775807
                assert len(requests) == 2
                echo_id = f"shoplazza-python-echo-{uuid4().hex}"
                await client.start_flow(flow, echo_id, connector.GetShopInput())
                rejected = await asyncio.wait_for(client.wait_for_flow(echo_id, timedelta(seconds=25)), 30)
                assert rejected.status == dex.FlowStatus.FAILED
                assert "test-shoplazza-token" not in (rejected.error_message or "")
                assert len(requests) == 3
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
