# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Ads Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import TypeVar
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.google_ads import (
    AccessibleCustomers,
    CampaignMutationResult,
    CampaignPage,
    CampaignRow,
    Client,
    Config,
    CreateCampaignInput,
    Credentials,
    GetCampaignInput,
    ListAccessibleCustomersInput,
    ListCampaignsInput,
    UpdateCampaignStatusInput,
    new_connection,
)

from .campaigns import (
    CreateCampaignFlow,
    GetCampaignFlow,
    ListCampaignsFlow,
    RemoveCampaignFlow,
    UpdateCampaignStatusFlow,
)
from .flow import CONNECTION_NAME, CustomersFlow


@pytest.mark.asyncio
async def test_customers_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-google-ads-token"
        assert request.url.path == "/v26/customers:listAccessibleCustomers"
        assert not request.url.query
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "resourceNames": ["customers/1234567890"],
            },
        )

    reference = ConnectionRef("google-ads", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-google-ads-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = CustomersFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google_ads-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListAccessibleCustomersInput(max_customers=2))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(AccessibleCustomers).resource_names[0] == "customers/1234567890"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_campaign_flows(tmp_path: Path) -> None:
    """Exercise campaign reads, writes, and fenced retry through a real Dex Worker."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    customer = "1234567890"
    campaign = f"customers/{customer}/campaigns/42"
    budget = f"customers/{customer}/campaignBudgets/7"
    manager = "9876543210"
    creates: list[object] = []
    attempts: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.headers["login-customer-id"] == manager
        assert request.headers["authorization"] == "Bearer synthetic-google-ads-token"
        document = json.loads(request.content)
        if request.url.path.endswith("/googleAds:search"):
            if "pageToken" in document:
                assert "segments.date DURING LAST_7_DAYS" in document["query"]
                attempts.append("list")
            else:
                assert document["query"].endswith("campaign.id = 42")
                attempts.append("get")
            return httpx.Response(
                200,
                json={"results": [{"campaign": {"resourceName": campaign, "id": "42", "status": "PAUSED"}}]},
            )
        assert request.url.path.endswith("/campaigns:mutate")
        [operation] = document["operations"]
        if "create" in operation:
            assert operation["create"]["status"] == "PAUSED"
            assert operation["create"]["campaignBudget"] == budget
            creates.append(operation)
            attempts.append("create")
            if len(creates) == 1:
                return httpx.Response(503)
        elif "update" in operation:
            assert operation == {
                "updateMask": "status",
                "update": {"resourceName": campaign, "status": "PAUSED"},
            }
            attempts.append("update")
        else:
            assert operation == {"remove": campaign}
            attempts.append("remove")
        return httpx.Response(200, json={"results": [{"resourceName": campaign}]})

    reference = ConnectionRef("google-ads", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-google-ads-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create = CreateCampaignFlow(connection)
        list_campaigns = ListCampaignsFlow(connection)
        get = GetCampaignFlow(connection)
        update = UpdateCampaignStatusFlow(connection)
        remove = RemoveCampaignFlow(connection)
        registry = dex.Registry([create, list_campaigns, get, update, remove], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                prefix = f"google-ads-python-{uuid4().hex}"
                created = await _run_campaign_flow(
                    client,
                    f"{prefix}-create",
                    create,
                    CreateCampaignInput(
                        customer, manager, "Example", budget, "DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING"
                    ),
                    CampaignMutationResult,
                )
                listed = await _run_campaign_flow(
                    client,
                    f"{prefix}-list",
                    list_campaigns,
                    ListCampaignsInput(
                        customer_id=customer, manager_customer_id=manager, date_range="LAST_7_DAYS"
                    ),
                    CampaignPage,
                )
                campaign_ids = GetCampaignInput(customer, manager, "42")
                found = await _run_campaign_flow(client, f"{prefix}-get", get, campaign_ids, CampaignRow)
                updated = await _run_campaign_flow(
                    client,
                    f"{prefix}-update",
                    update,
                    UpdateCampaignStatusInput(customer, manager, "42", "PAUSED"),
                    CampaignMutationResult,
                )
                removed = await _run_campaign_flow(
                    client, f"{prefix}-remove", remove, campaign_ids, CampaignMutationResult
                )
                assert listed.rows[0].campaign.resource_name == campaign
                assert found.campaign.resource_name == campaign
                assert all(result.resource_name == campaign for result in (created, updated, removed))
                assert attempts == ["create", "create", "list", "get", "update", "remove"]
                assert len(creates) == 2 and creates[0] == creates[1]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


async def _run_campaign_flow(
    client: dex.AsyncClient, flow_id: str, flow: dex.Flow[_Input], flow_input: _Input, output: type[_Output]
) -> _Output:
    await client.start_flow(flow, flow_id, flow_input)
    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=35)), 40)
    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
    return result.single_output(output)
