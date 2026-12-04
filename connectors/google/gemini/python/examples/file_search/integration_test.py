# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Gemini File Search Flow."""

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

from dex_connectors.google_gemini import (
    Client,
    Config,
    CreateFileSearchStoreInput,
    Credentials,
    DeleteFileSearchStoreOutput,
    FileSearchStore,
    ListFileSearchStoresInput,
    new_connection,
)
from examples.file_search.flow import (
    CONNECTION_NAME,
    InspectFileSearchStoreFlow,
    TemporaryFileSearchStoreFlow,
)


@pytest.mark.asyncio
async def test_file_search_store_flows_retry_503(tmp_path: Path) -> None:
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    paths: list[str] = []
    store = {"name": "fileSearchStores/docs", "displayName": "Manuals"}

    writes: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            writes.append(request.method)
            assert request.url.path == "/v1beta/fileSearchStores"
            assert json.loads(request.content) == {"displayName": "Temporary"}
            return httpx.Response(201, json={"name": "fileSearchStores/temp", "displayName": "Temporary"})
        if request.method == "DELETE":
            writes.append(request.method)
            assert request.url.path == "/v1beta/fileSearchStores/temp"
            assert not request.url.query
            return httpx.Response(503 if writes.count("DELETE") == 1 else 204)
        paths.append(request.url.path)
        assert request.method == "GET"
        assert request.headers["x-goog-api-key"] == "AIzaSENTINEL-test-key_0123456789"
        if request.url.path == "/v1beta/fileSearchStores":
            assert request.url.params["pageSize"] == "1"
            return httpx.Response(200, json={"fileSearchStores": [store]})
        assert request.url.path == "/v1beta/fileSearchStores/docs"
        return httpx.Response(503) if len(paths) == 2 else httpx.Response(200, json=store)

    reference = ConnectionRef("google", CONNECTION_NAME)
    credentials = Credentials(SecretString("AIzaSENTINEL-test-key_0123456789"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345/v1beta"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = InspectFileSearchStoreFlow(connection)
        temporary = TemporaryFileSearchStoreFlow(connection)
        registry = dex.Registry([flow, temporary], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"gemini-stores-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListFileSearchStoresInput(page_size=1))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(FileSearchStore) == FileSearchStore(store["name"], "Manuals")
                assert paths == [
                    "/v1beta/fileSearchStores",
                    "/v1beta/fileSearchStores/docs",
                    "/v1beta/fileSearchStores/docs",
                ]
                write_id = f"gemini-python-temporary-{uuid4().hex}"
                await client.start_flow(temporary, write_id, CreateFileSearchStoreInput("Temporary"))
                deleted = await asyncio.wait_for(client.wait_for_flow(write_id, timedelta(seconds=25)), 30)
                assert deleted.status == dex.FlowStatus.COMPLETED, deleted.error_message
                assert deleted.single_output(DeleteFileSearchStoreOutput).name == "fileSearchStores/temp"
                assert writes == ["POST", "DELETE", "DELETE"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
