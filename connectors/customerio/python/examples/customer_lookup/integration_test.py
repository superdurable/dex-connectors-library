# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Customerio Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.customerio import (
    CampaignMetrics,
    CampaignsPage,
    CampaignSummary,
    Client,
    Config,
    Credentials,
    CustomerLookupPage,
    new_connection,
)

from .flow import CONNECTION_NAME, CustomerLookupFlow, CustomerLookupRequest
from .get_campaign import GetCampaignFlow, GetCampaignRequest
from .get_campaign_metrics import GetCampaignMetricsFlow, GetCampaignMetricsRequest
from .list_campaigns import ListCampaignsFlow, ListCampaignsRequest


@pytest.mark.asyncio
async def test_customer_lookup_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/v1/customers"
        assert request.headers["Authorization"] == "Bearer sample-customerio-private-key"
        assert request.url.params["email"] == "person@example.com"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "results": [{"cio_id": "a3000001", "email": "person@example.com", "id": 2}],
            },
        )

    reference = ConnectionRef("customerio", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-customerio-private-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = CustomerLookupFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"customerio-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, CustomerLookupRequest(email="person@example.com"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(CustomerLookupPage).email == "person@example.com"
                assert result.single_output(CustomerLookupPage).customer_ids == ("a3000001",)
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_campaign_reads_use_the_project_connection(tmp_path: Path) -> None:
    """Run the three campaign factories across a real Worker and validate the metrics retry."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    metrics_calls = 0
    campaign = {"id": 5, "name": "Welcome", "active": True, "state": "running"}

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal metrics_calls
        assert request.method == "GET"
        assert request.headers["Authorization"] == "Bearer sample-customerio-private-key"
        if request.url.path == "/v1/campaigns/5":
            return httpx.Response(200, json={"campaign": campaign})
        if request.url.path == "/v1/campaigns":
            return httpx.Response(200, json={"campaigns": [campaign]})
        assert request.url.path == "/v1/campaigns/5/metrics"
        assert dict(request.url.params) == {"end": "20", "res": "days", "start": "10", "version": "2"}
        metrics_calls += 1
        return (
            httpx.Response(503)
            if metrics_calls == 1
            else httpx.Response(200, json={"metric": {"series": {"Sent": [0, 7]}}})
        )

    reference = ConnectionRef("customerio", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-customerio-private-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
        provider = Client(Config(), StaticCredentialProvider({reference: credentials}), http)
        connection = new_connection(provider, reference)
        detail = GetCampaignFlow(connection)
        listing = ListCampaignsFlow(connection)
        metrics = GetCampaignMetricsFlow(connection)
        registry = dex.Registry([detail, listing, metrics], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        serving = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                detail_id = f"cio-detail-{uuid4().hex}"
                await client.start_flow(detail, detail_id, GetCampaignRequest(5))
                result = await client.wait_for_flow(detail_id, timedelta(seconds=30))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                summary = result.single_output(CampaignSummary)
                assert summary == CampaignSummary(5, "Welcome", True, "running")
                list_id = f"cio-list-{uuid4().hex}"
                await client.start_flow(listing, list_id, ListCampaignsRequest())
                result = await client.wait_for_flow(list_id, timedelta(seconds=30))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(CampaignsPage).campaigns == (summary,)
                metrics_id = f"cio-metrics-{uuid4().hex}"
                await client.start_flow(metrics, metrics_id, GetCampaignMetricsRequest(5, 10, 20, "days"))
                result = await client.wait_for_flow(metrics_id, timedelta(seconds=30))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(CampaignMetrics) == CampaignMetrics(5, {"Sent": (0, 7)})
                assert metrics_calls == 2
        finally:
            await worker.stop()
            await serving
            cache.close()
            await connection.aclose()
