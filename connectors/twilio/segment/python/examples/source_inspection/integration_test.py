# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Segment Python Flow."""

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

from dex_connectors.twilio_segment import (
    Client,
    Config,
    Credentials,
    DeletedSource,
    GetSourceInput,
    ListSourcesInput,
    SourcePage,
    SourceProfile,
    new_connection,
)

from .flow import CONNECTION_NAME, SourceInspectionFlow
from .lifecycle import SourceLifecycleFlow, SourceLifecycleRequest, SourceListingFlow


@pytest.mark.asyncio
async def test_source_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    management_requests: list[httpx.Request] = []
    source = {"id": "source123", "slug": "my-source", "name": "My Source", "writeKeys": ["synthetic-secret"]}

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer sample-segment-api-key"
        if request.method != "GET" or request.url.path == "/api/sources":
            management_requests.append(request)
            if request.method == "GET":
                assert request.url.params["pagination.count"] == "2"
                assert request.url.params["pagination.cursor"] == "previous+page=="
                return httpx.Response(
                    200,
                    json={
                        "data": {"sources": [source], "pagination": {"current": "next==", "totalEntries": 1}}
                    },
                )
            if request.method == "POST":
                assert request.url.path == "/api/sources"
                if len(management_requests) == 2:
                    return httpx.Response(503)
                return httpx.Response(201, json={"data": {"source": source}})
            assert request.url.path == "/api/sources/source123"
            if request.method == "PATCH":
                return httpx.Response(200, json={"data": {"source": {**source, "name": "Renamed"}}})
            assert request.method == "DELETE"
            return httpx.Response(200, json={"data": {"status": "SUCCESS"}})
        requests.append(request)
        assert request.url.path == "/api/sources/source123"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "data": {"source": {"id": "source123", "slug": "my-source", "name": "My Source"}},
            },
        )

    reference = ConnectionRef("segment", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-segment-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = SourceInspectionFlow(connection)
        listing = SourceListingFlow(connection)
        lifecycle = SourceLifecycleFlow(connection)
        registry = dex.Registry([flow, listing, lifecycle], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"segment-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetSourceInput(source_id="source123"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(SourceProfile).id == "source123"
                assert result.single_output(SourceProfile).slug == "my-source"
                assert result.single_output(SourceProfile).name == "My Source"
                assert len(requests) == 2

                listing_id = f"segment-python-listing-{uuid4().hex}"
                await client.start_flow(listing, listing_id, ListSourcesInput(2, "previous+page=="))
                listed = await asyncio.wait_for(client.wait_for_flow(listing_id, timedelta(seconds=25)), 30)
                assert listed.status == dex.FlowStatus.COMPLETED, listed.error_message
                assert listed.single_output(SourcePage) == SourcePage(
                    (SourceProfile("source123", "my-source", "My Source"),), "next==", 1
                )

                lifecycle_id = f"segment-python-lifecycle-{uuid4().hex}"
                await client.start_flow(
                    lifecycle, lifecycle_id, SourceLifecycleRequest("my-source", "test-meta", "Renamed")
                )
                completed = await asyncio.wait_for(
                    client.wait_for_flow(lifecycle_id, timedelta(seconds=25)), 30
                )
                assert completed.status == dex.FlowStatus.COMPLETED, completed.error_message
                assert completed.single_output(DeletedSource) == DeletedSource("source123")
                assert [request.method for request in management_requests] == [
                    "GET",
                    "POST",
                    "POST",
                    "PATCH",
                    "DELETE",
                ]
                create = {"slug": "my-source", "metadataId": "test-meta", "enabled": False}
                assert [json.loads(request.content) for request in management_requests[1:-1]] == [
                    create,
                    create,
                    {"name": "Renamed"},
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
