# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Jinshuju Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.jinshuju import (
    Client,
    Config,
    Credentials,
    ListFormsPageInput,
    ListFormsPageOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, ListFormsPageFlow


@pytest.mark.asyncio
async def test_forms_page_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        if len(requests) == 3:
            return httpx.Response(
                200,
                json={"total": 1, "count": 1, "data": [{"name": "Survey", "token": "echo:access-secret"}]},
            )
        return httpx.Response(
            200,
            json={
                "total": 9223372036854775807,
                "count": 1,
                "data": [{"name": "Survey", "token": "abc123"}],
                "next": "",
            },
        )

    reference = ConnectionRef("jinshuju", CONNECTION_NAME)
    credentials = Credentials(SecretString("access-secret"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider_client = Client(
            Config(timeout_seconds=0, max_response_bytes=0),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider_client, reference)
        flow = ListFormsPageFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"jinshuju-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListFormsPageInput(next="cursor+2="))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(ListFormsPageOutput)
                assert output.count == 1
                assert output.total == 9223372036854775807
                assert len(requests) == 2
                rejected_id = f"jinshuju-echo-{uuid4().hex}"
                await client.start_flow(flow, rejected_id, ListFormsPageInput())
                rejected = await asyncio.wait_for(
                    client.wait_for_flow(rejected_id, timedelta(seconds=25)), 30
                )
                assert rejected.status == dex.FlowStatus.FAILED
                assert "access-secret" not in (rejected.error_message or "")
                assert len(requests) == 3
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
