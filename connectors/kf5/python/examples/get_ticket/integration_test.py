# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the KF5 Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.kf5 import Client, Config, Credentials, GetTicketInput, GetTicketOutput, new_connection

from .flow import CONNECTION_NAME, GetTicketFlow


@pytest.mark.asyncio
async def test_get_ticket_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    ticket_id = 2**63 - 1
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == f"https://agent.kf5.com/apiv2/tickets/{ticket_id}.json"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "ticket": {
                    "id": ticket_id,
                    "status": "open",
                    "priority": "normal",
                    "type": "question",
                    "created_at": "2026-11-13 10:00:00",
                    "updated_at": "2026-11-13 11:00:00",
                }
            },
        )

    reference = ConnectionRef("kf5", CONNECTION_NAME)
    credentials = Credentials("agent", SecretString("agent@example.com"), SecretString("private-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider_client = Client(Config(), StaticCredentialProvider({reference: credentials}), http_client)
        connection = new_connection(provider_client, reference)
        flow = GetTicketFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"kf5-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetTicketInput(ticket_id=ticket_id))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(GetTicketOutput)
                assert output.ticket_id == ticket_id
                assert output.status == "open"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
