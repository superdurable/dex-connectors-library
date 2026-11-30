# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise a durable availability retry and verify its typed feed result."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef

from dex_connectors.superdurable_web_feed import Client, Config, Feed, new_connection

from .flow import CONNECTION_NAME, FeedRequest, WebFeedReadFeedFlow


async def read_with_worker(provider: Client, url: str, directory: Path) -> Feed:
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    connection = new_connection(provider, ConnectionRef("web-feed", CONNECTION_NAME))
    flow = WebFeedReadFeedFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(directory / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = f"web-feed-python-{uuid4().hex}"
            await client.start_flow(flow, flow_id, FeedRequest(url=url, limit=2))
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=35)), 40)
            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
            return result.single_output(Feed)
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await connection.aclose()


async def test_read_feed_retries_503(tmp_path: Path) -> None:
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            headers={"Content-Type": "application/rss+xml"},
            content=(
                b"<rss><channel><title>Engineering</title><item><guid>post-42</guid></item></channel></rss>"
            ),
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        result = await read_with_worker(Client(Config(), http_client), "https://example.com/feed", tmp_path)
    assert [str(request.url) for request in requests] == ["https://example.com/feed"] * 2
    assert result.title == "Engineering"
    assert result.items[0].id == "post-42"
