# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Google Search Console Python Flow."""

import asyncio
import json
import os
from collections.abc import Callable
from dataclasses import fields
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex.codec import CodecRegistry
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

import dex_connectors.google_search_console as console
from dex_connectors.google_search_console import (
    Client,
    Config,
    Credentials,
    ListSitesInput,
    SitesPage,
    new_connection,
)

from .flow import CONNECTION_NAME, SitesFlow
from .get_site import GetSiteFlow, GetSiteRequest
from .get_sitemap import GetSitemapFlow, GetSitemapRequest
from .inspect_url import InspectURLFlow, InspectURLRequest
from .list_sitemaps import ListSitemapsFlow, ListSitemapsRequest
from .query_search_analytics import QuerySearchAnalyticsFlow, QuerySearchAnalyticsRequest


@pytest.mark.asyncio
async def test_sites_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-search-console-token"
        assert request.url.path == "/webmasters/v3/sites"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={"siteEntry": [{"siteUrl": "sc-domain:example.com", "permissionLevel": "siteOwner"}]},
        )

    reference = ConnectionRef("google-search-console", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-search-console-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = SitesFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google-search-console-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListSitesInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(SitesPage).sites[0].site_url == "sc-domain:example.com"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.parametrize(
    ("flow_type", "request_type", "output_type", "scenario_name"),
    [
        (GetSiteFlow, GetSiteRequest, console.Site, "getSite-success"),
        (
            QuerySearchAnalyticsFlow,
            QuerySearchAnalyticsRequest,
            console.SearchAnalyticsResult,
            "querySearchAnalytics-success",
        ),
        (ListSitemapsFlow, ListSitemapsRequest, console.SitemapsPage, "listSitemaps-success"),
        (GetSitemapFlow, GetSitemapRequest, console.Sitemap, "getSitemap-success"),
        (InspectURLFlow, InspectURLRequest, console.URLInspectionResult, "inspectURL-success"),
    ],
)
async def test_search_console_query(
    tmp_path: Path,
    flow_type: Callable[[console.Connection], dex.Flow[Any]],
    request_type: type[Any],
    output_type: type[Any],
    scenario_name: str,
) -> None:
    """Verify a Go-recorded query through a real Worker and independently configured HTTP origins."""
    fixtures = json.loads(
        (
            Path(__file__).resolve().parents[6]
            / "conformance/connectors/google/search-console/scenarios.json"
        ).read_text()
    )
    scenario = next(row for row in fixtures["scenarios"] if row["name"] == scenario_name)
    exchange = scenario["exchanges"][0]
    requests = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.url.host == (
            "inspection.example" if scenario["operation"] == "inspectURL" else "sites.example"
        )
        assert request.method == exchange["method"] and request.url.path == exchange["path"]
        assert dict(request.url.params) == {k: v[0] for k, v in exchange.get("query", {}).items()}
        for key, values in exchange["requestHeaders"].items():
            assert request.headers[key] == values[0]
        if "requestBody" in exchange:
            assert json.loads(request.content) == exchange["requestBody"]
        else:
            assert request.content == b""
        requests.append(request)
        return httpx.Response(exchange["status"], content=exchange["body"])

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    wire_input = scenario["input"]
    input_value = request_type(
        **{
            f.name: wire_input[f.metadata.get("dex_json_name", f.name)]
            for f in fields(request_type)
            if f.metadata.get("dex_json_name", f.name) in wire_input
        }
    )
    reference = ConnectionRef("google-search-console", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("test-search-console-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="https://sites.example", inspection_base_url="https://inspection.example"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = flow_type(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google-search-console-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, input_value)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                encoded = CodecRegistry().resolve(output_type).encode(result.single_output(output_type)).data
                assert isinstance(encoded, (bytes, str))
                assert json.loads(encoded) == scenario["expected"]["output"]
                assert len(requests) == 1
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
