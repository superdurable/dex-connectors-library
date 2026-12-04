# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the runnable row lookup and lifecycle using a real Dex Worker."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.supabase import (
    Client,
    Config,
    Credentials,
    DeleteRowOutput,
    GetRowInput,
    GetRowOutput,
    new_connection,
)

from .lifecycle import CONNECTION_NAME, RowLifecycleFlow, RowLifecycleRequest, RowLookupFlow


async def test_insert_read_back_updates_and_deletes_without_resending(tmp_path: Path) -> None:
    """Recover an insert committed before a 500, then update and delete the same row."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[str] = []
    row = {"id": 1, "external_key": "test-row", "name": "Dex demo"}
    updated = {**row, "name": "Renamed"}

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/rest/v1/projects"
        assert request.headers["apikey"] == "test-token"
        requests.append(request.method)
        if request.method == "POST":
            assert request.headers["Prefer"] == "return=representation"
            assert json.loads(request.content) == {"external_key": "test-row", "name": "Dex demo"}
            return httpx.Response(500, json={})
        assert request.url.params["external_key"] == "eq.test-row"
        if request.method == "GET":
            assert request.url.params["limit"] == "1"
            return httpx.Response(200, json=[row])
        if request.method == "PATCH":
            assert request.headers["Prefer"] == "return=representation"
            assert json.loads(request.content) == {"name": "Renamed"}
            return httpx.Response(200, json=[updated])
        assert request.method == "DELETE"
        assert request.headers["Prefer"] == "return=representation"
        return httpx.Response(200, json=[updated])

    reference = ConnectionRef("supabase", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as transport:
        connection = new_connection(
            Client(
                Config(base_url="http://127.0.0.1:12345/rest/v1"),
                StaticCredentialProvider({reference: credentials}),
                transport,
            ),
            reference,
        )
        lookup = RowLookupFlow(connection)
        lifecycle = RowLifecycleFlow(connection)
        registry = dex.Registry([lookup, lifecycle], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                lookup_id = f"supabase-lookup-python-{uuid4().hex}"
                await client.start_flow(
                    lookup, lookup_id, GetRowInput("projects", "external_key", "test-row")
                )
                lookup_result = await client.wait_for_flow(lookup_id, timedelta(seconds=25))
                assert lookup_result.status == dex.FlowStatus.COMPLETED, lookup_result.error_message
                assert lookup_result.single_output(GetRowOutput).data == row

                lifecycle_id = f"supabase-lifecycle-python-{uuid4().hex}"
                await client.start_flow(
                    lifecycle, lifecycle_id, RowLifecycleRequest("projects", "test-row", "Renamed")
                )
                lifecycle_result = await client.wait_for_flow(lifecycle_id, timedelta(seconds=25))
                assert lifecycle_result.status == dex.FlowStatus.COMPLETED, lifecycle_result.error_message
                assert lifecycle_result.single_output(DeleteRowOutput).data == [updated]
                assert requests == ["GET", "POST", "GET", "PATCH", "DELETE"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
