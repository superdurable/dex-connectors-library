# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify Mingdao Query retry and persistence across a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.mingdao import (
    Client,
    Config,
    Credentials,
    ListWorksheetsInput,
    ListWorksheetsOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, MingdaoListWorksheetsFlow


@pytest.mark.asyncio
async def test_query_retries_503_and_persists_result(tmp_path: Path) -> None:
    """Commit the typed output after an availability retry."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        if len(requests) == 3:
            return httpx.Response(
                200, json={"success": True, "data": [{"id": "sheet-1", "name": "echo:sign-secret"}]}
            )
        return httpx.Response(
            200,
            content=(
                '{"success":true,"error_code":1,"data":[{"id":"sheet-123","na'
                'me":"客户表","remark":"private remark","privateRow":"private cu'
                'stomer"}]}'
            ),
        )

    reference = ConnectionRef("mingdao", CONNECTION_NAME)
    credentials = Credentials(SecretString("app-secret"), SecretString("sign-secret"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(timeout_seconds=0, max_response_bytes=0),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = MingdaoListWorksheetsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                flow_id = f"mingdao-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListWorksheetsInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert isinstance(result.single_output(ListWorksheetsOutput), ListWorksheetsOutput)
                assert len(requests) == 2
                rejected_id = f"mingdao-echo-{uuid4().hex}"
                await client.start_flow(flow, rejected_id, ListWorksheetsInput())
                rejected = await asyncio.wait_for(
                    client.wait_for_flow(rejected_id, timedelta(seconds=25)), 30
                )
                assert rejected.status == dex.FlowStatus.FAILED
                assert "sign-secret" not in (rejected.error_message or "")
                assert len(requests) == 3
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
