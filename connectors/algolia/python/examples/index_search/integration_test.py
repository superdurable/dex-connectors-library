# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify the Algolia Flows through a real Dex Worker and a simulated provider."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.algolia import (
    Client,
    Config,
    Credentials,
    IndexPage,
    IndexSummary,
    ListIndicesInput,
    SavedObject,
    new_connection,
)

from .flow import CONNECTION_NAME
from .index_maintenance import IndexListingFlow, RecordMaintenanceFlow, RecordMaintenanceRequest


@pytest.mark.asyncio
async def test_index_listing_and_record_maintenance(tmp_path: Path) -> None:
    """Check success and update retry across Dex Worker and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[tuple[str, str]] = []
    updates: list[object] = []

    def respond(request: httpx.Request) -> httpx.Response:
        assert request.headers["X-Algolia-Application-Id"] == "TESTAPP"
        path = request.url.raw_path.decode("ascii")
        requests.append((request.method, path))
        if path == "/1/indexes?hitsPerPage=20&page=1":
            return httpx.Response(200, json={"items": [{"name": "test-records", "entries": 1}], "nbPages": 2})
        if path.endswith("/partial?createIfNotExists=false"):
            updates.append(json.loads(request.content))
            if len(updates) == 1:
                return httpx.Response(503, headers={"Retry-After": "0"})
            return httpx.Response(200, json={"objectID": "example-1", "taskID": 123})
        assert path == "/1/indexes/test-records/example-1"
        if request.method == "DELETE":
            return httpx.Response(200, json={"deletedAt": "2023-06-27T14:42:38.831Z", "taskID": 124})
        assert request.method == "GET"
        return httpx.Response(200, json={"objectID": "example-1", "name": "Example", "private": "excluded"})

    reference = ConnectionRef("algolia", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials("TESTAPP", SecretString("synthetic-key"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/1"), credentials, http_client)
        connection = new_connection(provider, reference)
        listing = IndexListingFlow(connection)
        maintenance = RecordMaintenanceFlow(connection)
        registry = dex.Registry([listing, maintenance], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                listing_id = f"algolia-python-listing-{uuid4().hex}"
                await client.start_flow(listing, listing_id, ListIndicesInput(page=1, hits_per_page=20))
                listed = await asyncio.wait_for(client.wait_for_flow(listing_id, timedelta(seconds=25)), 30)
                assert listed.status == dex.FlowStatus.COMPLETED, listed.error_message
                assert listed.single_output(IndexPage) == IndexPage((IndexSummary("test-records", 1),), 2)

                maintenance_id = f"algolia-python-maintenance-{uuid4().hex}"
                await client.start_flow(
                    maintenance,
                    maintenance_id,
                    RecordMaintenanceRequest("test-records", "example-1", "Updated"),
                )
                deleted = await asyncio.wait_for(
                    client.wait_for_flow(maintenance_id, timedelta(seconds=25)), 30
                )
                assert deleted.status == dex.FlowStatus.COMPLETED, deleted.error_message
                assert deleted.single_output(SavedObject) == SavedObject("example-1", 124)
                assert [method for method, _ in requests] == ["GET", "GET", "POST", "POST", "DELETE"]
                assert updates == [{"name": "Updated"}, {"name": "Updated"}]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
