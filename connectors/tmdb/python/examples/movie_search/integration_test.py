# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise both catalog Flows through a real Worker with a deterministic HTTP provider."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.tmdb import (
    Client,
    Config,
    Credentials,
    Person,
    SearchPeopleInput,
    SearchTVInput,
    TVSeries,
    new_connection,
)

from .person import FindPersonFlow
from .series import FindSeriesFlow


async def test_search_then_lookup(tmp_path: Path) -> None:
    """Retry a throttled search, then retain the full provider ID across Steps."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    identifier = 2**63 - 1
    paths: list[str] = []

    def reply(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer test-token"
        path = request.url.path
        paths.append(path)
        if len(paths) == 1:
            return httpx.Response(429)
        if path in {"/3/search/tv", "/3/search/person"}:
            assert request.url.params["query"] == "Example"
            return httpx.Response(200, json={"page": 1, "results": [{"id": identifier}]})
        assert path in {f"/3/tv/{identifier}", f"/3/person/{identifier}"}
        return httpx.Response(200, json={"id": identifier, "name": "Selected detail"})

    reference = ConnectionRef("tmdb", "tmdb")
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(reply)) as http_client:
        connection = new_connection(Client(Config(), credentials, http_client), reference)
        series = FindSeriesFlow(connection)
        person = FindPersonFlow(connection)
        registry = dex.Registry([series, person], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, request, output_type in (
                    (series, SearchTVInput("Example"), TVSeries),
                    (person, SearchPeopleInput("Example"), Person),
                ):
                    flow_id = f"tmdb-python-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, request)
                    result = await client.wait_for_flow(flow_id, timedelta(seconds=40))
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    assert (output.id, output.name) == (identifier, "Selected detail")
                assert paths == [
                    "/3/search/tv",
                    "/3/search/tv",
                    f"/3/tv/{identifier}",
                    "/3/search/person",
                    f"/3/person/{identifier}",
                ]
        finally:
            await worker.stop()
            await task
            cache.close()
