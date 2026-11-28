# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Instagram Business Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.meta_instagram_business import (
    Client,
    Config,
    Credentials,
    ListMediaInput,
    MediaListPage,
    new_connection,
)

from .account_media import AccountMedia, AccountMediaFlow, AccountRequest
from .flow import CONNECTION_NAME, MediaListFlow


@pytest.mark.asyncio
async def test_media_list_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-instagram-token"
        assert request.url.path == "/17900000000000001/media"
        assert request.url.params["after"] == "cursor"
        assert request.url.params["limit"] == "100"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": "17900000000000001",
                        "caption": "Hello",
                        "timestamp": "2026-11-08T10:00:00+0000",
                        "permalink": "https://www.instagram.com/p/example/",
                        "media_type": "IMAGE",
                    }
                ],
            },
        )

    reference = ConnectionRef("instagram-business", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-instagram-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = MediaListFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"instagram-business-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, ListMediaInput(ig_user_id="17900000000000001", after="cursor")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(MediaListPage).media[0].id == "17900000000000001"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_account_media_retries_only_detail_and_handles_empty_page(tmp_path: Path) -> None:
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    paths: list[str] = []
    media = {"id": "222", "media_type": "IMAGE", "timestamp": "2026-11-08", "caption": "Listed"}

    def answer(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        paths.append(path)
        assert request.method == "GET"
        assert request.headers["Authorization"] == "Bearer synthetic-instagram-token"
        if path in ("/111", "/333"):
            assert request.url.params["fields"] == "id,username,media_count"
            return httpx.Response(
                200, json={"id": path[1:], "username": "publisher", "media_count": 1, "private": "omitted"}
            )
        if path.endswith("/media"):
            assert request.url.params["limit"] == "100"
            return httpx.Response(200, json={"data": [media] if path == "/111/media" else []})
        assert path == "/222"
        assert request.url.params["fields"] == "id,caption,media_type,timestamp,permalink"
        if paths.count("/222") == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={**media, "caption": "Detail", "private": "omitted"})

    reference = ConnectionRef("instagram-business", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-instagram-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = AccountMediaFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for account_id in ("111", "333"):
                    flow_id = f"instagram-account-python-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, AccountRequest(account_id))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    profile = result.single_output(AccountMedia)
                    assert profile.account.id == account_id
                    assert profile.account.username == "publisher" and profile.account.media_count == 1
                    if account_id == "111":
                        assert (
                            profile.media is not None
                            and profile.media.id == "222"
                            and profile.media.caption == "Detail"
                        )
                    else:
                        assert profile.media is None
            assert paths == ["/111", "/111/media", "/222", "/222", "/333", "/333/media"]
        finally:
            await worker.stop()
            await task
            cache.close()
            await connection.aclose()
