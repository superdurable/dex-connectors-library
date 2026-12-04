# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Plaid Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.plaid import (
    AccountsSnapshot,
    AccountSummary,
    Client,
    Config,
    Credentials,
    GetAccountsInput,
    ItemRemoval,
    ItemSummary,
    new_connection,
)

from .flow import CONNECTION_NAME, AccountsInspectionFlow
from .item_disconnection import DisconnectItemRequest, ItemDisconnectionFlow
from .item_inspection import InspectItemRequest, ItemInspectionFlow


@pytest.mark.asyncio
async def test_plaid_item_lifecycle(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "POST"
        assert request.headers["PLAID-CLIENT-ID"] == "sample-plaid-client-id"
        assert request.headers["PLAID-SECRET"] == "sample-plaid-secret"
        assert request.read() == b'{"access_token":"sample-plaid-access-token"}'
        if request.url.path == "/api/item/get":
            return httpx.Response(200, json={"item": {"item_id": "item_123456", "products": ["auth"]}})
        if request.url.path == "/api/item/remove":
            if sum(sent.url.path == request.url.path for sent in requests) == 1:
                return httpx.Response(200, json={})
            return httpx.Response(400, json={"error_type": "ITEM_ERROR", "error_code": "ITEM_NOT_FOUND"})
        assert request.url.path == "/api/accounts/get"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "item": {"item_id": "item_123456"},
                "accounts": [{"account_id": "account_123456", "type": "depository", "subtype": "checking"}],
            },
        )

    reference = ConnectionRef("plaid", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("sample-plaid-client-id"),
        SecretString("sample-plaid-secret"),
        SecretString("sample-plaid-access-token"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = AccountsInspectionFlow(connection)
        item_lookup = ItemInspectionFlow(connection)
        disconnection = ItemDisconnectionFlow(connection)
        registry = dex.Registry([flow, item_lookup, disconnection], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"plaid-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetAccountsInput(item_id="item_123456"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(AccountsSnapshot).item_id == "item_123456"
                assert result.single_output(AccountsSnapshot).accounts == (
                    AccountSummary("account_123456", "depository", "checking"),
                )
                assert len(requests) == 2
                lookup_id = f"plaid-item-{uuid4().hex}"
                await client.start_flow(item_lookup, lookup_id, InspectItemRequest())
                lookup = await asyncio.wait_for(client.wait_for_flow(lookup_id, timedelta(seconds=25)), 30)
                assert lookup.status == dex.FlowStatus.COMPLETED, lookup.error_message
                assert lookup.single_output(ItemSummary) == ItemSummary("item_123456", "", ("auth",))
                assert [request.url.path for request in requests[2:]] == ["/api/item/get"]

                removal_id = f"plaid-removal-{uuid4().hex}"
                await client.start_flow(disconnection, removal_id, DisconnectItemRequest())
                removal = await asyncio.wait_for(client.wait_for_flow(removal_id, timedelta(seconds=25)), 30)
                assert removal.status == dex.FlowStatus.COMPLETED, removal.error_message
                assert removal.single_output(ItemRemoval) == ItemRemoval(True)
                assert [request.url.path for request in requests[3:]] == [
                    "/api/item/remove",
                    "/api/item/remove",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
