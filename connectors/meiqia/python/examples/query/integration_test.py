# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify Meiqia Query retry and persistence across a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.meiqia import (
    Client,
    Config,
    Credentials,
    GetConversationInput,
    GetConversationOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, MeiqiaGetConversationFlow


@pytest.mark.asyncio
async def test_query_retries_503_and_persists_result(tmp_path: Path) -> None:
    """Commit the typed output after an availability retry."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    conversation_id = 2**63 - 1
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == f"https://api.meiqia.com/v1/conversations/{conversation_id}"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "conv_id": conversation_id,
                "conv_start_tm": "2026-11-13 10:00:00",
                "conv_end_tm": "2026-11-13 10:20:00",
                "main_channel": "web",
                "conv_content": [{"content": "private message"}],
                "client_info": {"name": "private"},
            },
        )

    reference = ConnectionRef("meiqia", CONNECTION_NAME)
    credentials = Credentials(SecretString("private-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(), StaticCredentialProvider({reference: credentials}), http_client)
        connection = new_connection(provider, reference)
        flow = MeiqiaGetConversationFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                flow_id = f"meiqia-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetConversationInput(conversation_id))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(GetConversationOutput).conversation_id == conversation_id
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
