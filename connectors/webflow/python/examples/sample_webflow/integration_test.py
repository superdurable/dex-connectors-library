# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the collection schema Flow through a real Worker with a deterministic HTTP provider."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.webflow import (
    Client,
    Config,
    Credentials,
    GetCollectionOutput,
    ListCollectionsInput,
    new_connection,
)

from .collection_schema import CollectionSchemaFlow


async def test_schema_retry_and_empty_site(tmp_path: Path) -> None:
    """Retry a throttled list, discover its schema, and complete an empty site without a detail request."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    site_id, collection_id, empty_site = "a" * 24, "b" * 24, "c" * 24
    paths: list[str] = []

    def reply(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer test-token"
        path = request.url.path
        paths.append(path)
        if path == f"/v2/sites/{site_id}/collections":
            if len(paths) == 1:
                return httpx.Response(429)
            return httpx.Response(200, json={"collections": [{"id": collection_id}]})
        if path == f"/v2/sites/{empty_site}/collections":
            return httpx.Response(200, json={"collections": []})
        assert path == f"/v2/collections/{collection_id}"
        return httpx.Response(200, json={"id": collection_id, "fields": [{"slug": "title"}]})

    reference = ConnectionRef("webflow", "webflow")
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(reply)) as http_client:
        connection = new_connection(Client(Config(), credentials, http_client), reference)
        flow = CollectionSchemaFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for site, expected in [
                    (site_id, {"id": collection_id, "fields": [{"slug": "title"}]}),
                    (empty_site, None),
                ]:
                    flow_id = f"webflow-python-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, ListCollectionsInput(site))
                    result = await client.wait_for_flow(flow_id, timedelta(seconds=40))
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(GetCollectionOutput).data == expected
                assert paths == [
                    f"/v2/sites/{site_id}/collections",
                    f"/v2/sites/{site_id}/collections",
                    f"/v2/collections/{collection_id}",
                    f"/v2/sites/{empty_site}/collections",
                ]
        finally:
            await worker.stop()
            await task
            cache.close()
