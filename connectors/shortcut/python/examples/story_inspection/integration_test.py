# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Shortcut Python Flow."""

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

from dex_connectors.shortcut import (
    Client,
    Config,
    Credentials,
    DeleteStoryOutput,
    GetStoryInput,
    SearchStoriesInput,
    SearchStoriesOutput,
    StoryMetadata,
    new_connection,
)

from .flow import CONNECTION_NAME, StoryInspectionFlow
from .lifecycle import StoryLifecycleFlow, StoryLifecycleRequest, StorySearchFlow


@pytest.mark.asyncio
async def test_story_flows_retry_and_complete(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    attempts: dict[str, int] = {}
    story = {
        "id": 12345,
        "name": "Example story",
        "story_type": "chore",
        "workflow_state_id": 678,
        "archived": False,
    }

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        method, path = request.method, request.url.path
        attempts[method] = attempts.get(method, 0) + 1
        if method == "GET" and path.endswith("/search/stories"):
            assert request.url.params["query"] == "is:story"
            return httpx.Response(200, json={"data": [story], "total": 1})
        if method == "GET":
            return httpx.Response(503) if attempts[method] == 1 else httpx.Response(200, json=story)
        if method == "POST":
            assert json.loads(request.content) == {
                "name": "Example story",
                "story_type": "chore",
                "workflow_state_id": 678,
            }
            if attempts[method] == 1:
                return httpx.Response(503)
            return httpx.Response(201, json=story)
        if method == "PUT":
            assert json.loads(request.content) == {"name": "Renamed story"}
            return httpx.Response(200, json={**story, "name": "Renamed story"})
        assert method == "DELETE" and path.endswith("/stories/12345")
        if attempts[method] == 1:
            return httpx.Response(500)
        return httpx.Response(404, json={"message": "not found"})

    reference = ConnectionRef("shortcut", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-shortcut-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/v3"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = StoryInspectionFlow(connection)
        search = StorySearchFlow(connection)
        lifecycle = StoryLifecycleFlow(connection)
        registry = dex.Registry([flow, search, lifecycle], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"shortcut-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetStoryInput(story_id="12345"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(StoryMetadata).story_id == "12345"
                search_id = f"shortcut-search-python-{uuid4().hex}"
                await client.start_flow(search, search_id, SearchStoriesInput(query="is:story"))
                search_result = await asyncio.wait_for(
                    client.wait_for_flow(search_id, timedelta(seconds=25)), 30
                )
                assert search_result.status == dex.FlowStatus.COMPLETED, search_result.error_message
                assert [
                    story.story_id for story in search_result.single_output(SearchStoriesOutput).stories
                ] == ["12345"]

                lifecycle_id = f"shortcut-lifecycle-python-{uuid4().hex}"
                await client.start_flow(
                    lifecycle, lifecycle_id, StoryLifecycleRequest("678", "Example story", "Renamed story")
                )
                lifecycle_result = await asyncio.wait_for(
                    client.wait_for_flow(lifecycle_id, timedelta(seconds=25)), 30
                )
                assert lifecycle_result.status == dex.FlowStatus.COMPLETED, lifecycle_result.error_message
                assert lifecycle_result.single_output(DeleteStoryOutput).story_id == "12345"
                assert [request.method for request in requests] == [
                    "GET",
                    "GET",
                    "GET",
                    "POST",
                    "POST",
                    "PUT",
                    "DELETE",
                    "DELETE",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
