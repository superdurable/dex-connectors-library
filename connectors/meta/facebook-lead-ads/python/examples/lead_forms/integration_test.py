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
    GetLeadInput,
    LeadFormsPage,
    LeadMetadata,
    ListLeadFormsInput,
    new_connection,
)

from .flow import CONNECTION_NAME, LeadFormsFlow
from .lead_inspection import LeadInspectionFlow


@pytest.mark.asyncio
async def test_lead_forms_retries_transient_graph_error(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-page-token"
        if request.url.path == "/321":
            assert dict(request.url.params) == {"fields": "id,created_time,form_id,ad_id"}
            return httpx.Response(
                200,
                json={
                    "ID": "321",
                    "FORM_ID": "123",
                    "AD_ID": None,
                    "CREATED_TIME": "2026-11-01",
                    "field_data": [{"name": "ignored"}],
                },
            )
        assert request.url.path == "/123456789/leadgen_forms"
        assert request.url.params["after"] == "界" * 1365 + "a"
        assert request.url.params["limit"] == "100"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(400, json={"ERROR": {"IS_TRANSIENT": True}})
        return httpx.Response(
            200,
            json={
                "data": [{"id": "241234567890123", "name": "Contact request", "status": "ACTIVE"}],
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
        flow = LeadFormsFlow(connection)
        inspection = LeadInspectionFlow(connection)
        registry = dex.Registry([flow, inspection], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"facebook-lead-ads-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, ListLeadFormsInput(page_id="123456789", after="界" * 1365 + "a")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(LeadFormsPage).forms[0].id == "241234567890123"
                assert len(requests) == 2
                inspection_id = f"inspect-lead-python-{uuid4().hex}"
                await client.start_flow(inspection, inspection_id, GetLeadInput("321"))
                result = await client.wait_for_flow(inspection_id, timedelta(seconds=25))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(LeadMetadata) == LeadMetadata("321", "123", "", "2026-11-01")
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
