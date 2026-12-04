# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Facebook Lead Ads Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.meta_facebook_lead_ads import (
    Client,
    Config,
    Credentials,
    LeadsPage,
    new_connection,
)

from .flow import CONNECTION_NAME, FormLeadsFlow, FormLeadsRequest


@pytest.mark.asyncio
async def test_form_leads_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-page-token"
        assert request.url.path == "/123456789/leads"
        if request.url.params["after"] == "provider-echo":
            requests.append(request)
            return httpx.Response(
                200, content=br'{"data":[],"paging":{"cursors":{"after":"synthetic-page-\u0074oken"}}}'
            )
        assert request.url.params["after"] == "cursor"
        assert request.url.params["limit"] == "100"
        assert request.url.params["fields"] == "id,created_time,form_id,ad_id"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "paging": {"cursors": {"after": "next-token"}},
                "data": [
                    {
                        "id": "241234567890123",
                        "created_time": "2026-11-01",
                        "form_id": "123456789",
                        "field_data": ["ignored answer"],
                    }
                ],
            },
        )

    reference = ConnectionRef("facebook-lead-ads", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-page-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = FormLeadsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"facebook-lead-ads-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, FormLeadsRequest(form_id="123456789", after="cursor"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(LeadsPage).leads[0].id == "241234567890123"
                assert result.single_output(LeadsPage).next_cursor == "next-token"
                assert "ignored answer" not in repr(result.single_output(LeadsPage))
                assert len(requests) == 2

                echo_id = f"facebook-lead-echo-{uuid4().hex}"
                await client.start_flow(flow, echo_id, FormLeadsRequest("123456789", "provider-echo"))
                rejected = await asyncio.wait_for(client.wait_for_flow(echo_id, timedelta(seconds=25)), 30)
                assert rejected.status == dex.FlowStatus.FAILED
                assert "synthetic-page-token" not in (rejected.error_message or "")
                assert len(requests) == 3
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
