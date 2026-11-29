# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the X Python Flow."""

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
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.x_twitter import (
    Client,
    Config,
    Credentials,
    GetPostInput,
    PostMetadata,
    PostPage,
    new_connection,
    new_project_connection,
)

from .author_posts import AuthorPostsFlow, AuthorSelection
from .flow import CONNECTION_NAME, PostInspectionFlow


@pytest.mark.asyncio
async def test_post_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "data": {"id": "1845123456789012345", "text": "Example public Post"},
            },
        )

    reference = ConnectionRef("x-twitter", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-x-access-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/2"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = PostInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"x-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetPostInput(post_id="1845123456789012345"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(PostMetadata).id == "1845123456789012345"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_author_search_retries_without_repeating_profile(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.headers["Authorization"] == "Bearer sample-x-access-token"
        if request.url.path == "/2/users/by/username/Ada":
            return httpx.Response(200, json={"data": {"id": "123", "name": "Ada", "username": "ada"}})
        assert request.url.raw_path == b"/2/tweets/search/recent?max_results=10&query=from%3Aada"
        if len(requests) == 2:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "data": [{"id": "42", "text": "Recent Post"}],
                "meta": {"result_count": 1, "next_token": "page2="},
            },
        )

    module = "github.com/superdurable/dex-connectors-library/connectors/x/twitter/go"
    path = tmp_path / "connections.json"
    path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "x-twitter",
                        "connectionName": CONNECTION_NAME,
                        "provider": "x-twitter",
                        "modulePath": module,
                        "configuration": {"baseUrl": "http://127.0.0.1:12345/2"},
                        "credentials": {"access_token": "sample-x-access-token"},
                    }
                ],
            }
        )
    )
    path.chmod(0o600)
    project = await load_from_environment({"DEX_CONNECTOR_CONFIG_FILE": str(path)})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_project_connection(project, CONNECTION_NAME, http_client)
        flow = AuthorPostsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"x-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, AuthorSelection("Ada"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(PostPage) == PostPage(
                    (PostMetadata("42", "Recent Post"),), "page2="
                )
                assert [r.url.path for r in requests] == [
                    "/2/users/by/username/Ada",
                    "/2/tweets/search/recent",
                    "/2/tweets/search/recent",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()
