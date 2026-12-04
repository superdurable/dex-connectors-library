# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify kuaishou Query delivery across a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.kuaishou import Client, Config, Connection, Credentials, UserVideosPage, new_connection
from dex_connectors.kuaishou.kuaishoumock import Mock

from .flow import CONNECTION_NAME, ListUserVideosFlow, VideoPageRequest


@pytest.mark.asyncio
async def test_list_user_videos_flow_with_mock(tmp_path: Path) -> None:
    """Persist the manifest mock result through a real Dex Flow."""
    mock = Mock()
    output = await _run_query(tmp_path, mock.connection())
    assert output.next_cursor == "3xwn3kkerxj6g9n"


@pytest.mark.asyncio
async def test_retry_preserves_video_page(tmp_path: Path) -> None:
    """Verify retry delivery and the full view count through the Worker and Client."""
    requests = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "GET"
        assert request.url.path == "/openapi/photo/list"
        assert dict(request.url.params) == {
            "app_id": "app123",
            "access_token": "token456",
            "count": "20",
            "cursor": "priorID",
        }
        assert request.headers["Accept"] == "application/json"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200, json={"result": 1, "video_list": [{"photo_id": "last", "view_count": (1 << 63) - 1}]}
        )

    reference = ConnectionRef("kuaishou", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials("app123", SecretString("token456"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_connection(Client(Config(), credentials, http_client), reference)
        output = await _run_query(tmp_path, connection)
    assert len(requests) == 2
    assert output.next_cursor == "last"
    assert output.videos[0].view_count == (1 << 63) - 1


async def _run_query(tmp_path: Path, connection: Connection) -> UserVideosPage:
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    flow = ListUserVideosFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = f"kuaishou-python-{uuid4().hex}"
            await client.start_flow(flow, flow_id, VideoPageRequest(cursor="priorID"))
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
            return result.single_output(UserVideosPage)
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await connection.aclose()
