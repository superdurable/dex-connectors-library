# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Ads Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.linkedin_ads import (
    AdAccount,
    AdAccountsPage,
    Campaign,
    CampaignGroup,
    CampaignGroupsPage,
    CampaignsPage,
    Client,
    Config,
    Creative,
    CreativesPage,
    Credentials,
    GetAdAccountInput,
    GetCampaignGroupInput,
    GetCampaignInput,
    GetCreativeInput,
    ListAdAccountsInput,
    ListCampaignGroupsInput,
    ListCampaignsInput,
    ListCreativesInput,
    new_connection,
)

from .flow import CONNECTION_NAME, AccountsFlow
from .operations import (
    GetAdAccountFlow,
    GetCampaignFlow,
    GetCampaignGroupFlow,
    GetCreativeFlow,
    ListCampaignGroupsFlow,
    ListCampaignsFlow,
    ListCreativesFlow,
)


@pytest.mark.asyncio
async def test_accounts_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-linkedin-ads-token"
        assert request.url.path == "/rest/adAccounts"
        assert request.url.params["q"] == "search"
        assert request.url.params["pageSize"] == "2"
        assert request.headers["Linkedin-Version"] == "202609"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "elements": [{"id": 507404993, "name": "Example Account"}],
                "metadata": {},
            },
        )

    reference = ConnectionRef("linkedin-ads", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-linkedin-ads-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = AccountsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"linkedin_ads-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListAdAccountsInput(page_size=2))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(AdAccountsPage).accounts[0].id == "507404993"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_ads_resource_flows(tmp_path: Path) -> None:
    """Run every new resource Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/linkedin/ads/scenarios.json"
    cases = {
        "LinkedInAds" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] in (case["operation"] + "-found", case["operation"] + "-listed")
    }
    replies = {case["exchanges"][0]["path"]: case["exchanges"][0] for case in cases.values()}
    finder_attempts = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal finder_attempts
        assert request.headers["Authorization"] == "Bearer synthetic-linkedin-ads-token"
        exchange = replies[request.url.path]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        finder = exchange["requestHeaders"].get("X-Restli-Method", [None])[0]
        assert request.headers.get("X-RestLi-Method") == finder
        if finder:
            finder_attempts += 1
            if finder_attempts == 1:
                return httpx.Response(503)
        return httpx.Response(200, content=exchange["body"])

    reference = ConnectionRef("linkedin-ads", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-linkedin-ads-token"),
        SecretString("synthetic-refresh"),
    )
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListCampaignGroupsFlow(connection), ListCampaignGroupsInput, CampaignGroupsPage),
            (ListCampaignsFlow(connection), ListCampaignsInput, CampaignsPage),
            (ListCreativesFlow(connection), ListCreativesInput, CreativesPage),
            (GetAdAccountFlow(connection), GetAdAccountInput, AdAccount),
            (GetCampaignGroupFlow(connection), GetCampaignGroupInput, CampaignGroup),
            (GetCampaignFlow(connection), GetCampaignInput, Campaign),
            (GetCreativeFlow(connection), GetCreativeInput, Creative),
        ]
        registry = dex.Registry([flow for flow, _, _ in flows], allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, input_type, output_type in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"linkedin-ads-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert finder_attempts == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
