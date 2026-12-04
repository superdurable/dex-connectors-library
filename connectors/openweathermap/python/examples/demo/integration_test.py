# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the forecast Flow through a real Worker with a deterministic HTTP provider."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.openweathermap import (
    Client,
    Config,
    Credentials,
    ForecastOutput,
    WeatherInput,
    new_connection,
)

from .forecast import ForecastFlow


async def test_forecast_retry_and_timestamp(tmp_path: Path) -> None:
    """Retry a throttled forecast and preserve a signed 64-bit timestamp through Dex."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    identifier = 2**63 - 1
    paths: list[str] = []

    def reply(request: httpx.Request) -> httpx.Response:
        assert request.url.params["appid"] == "test-token"
        assert (request.url.params["lat"], request.url.params["lon"]) == ("0", "0")
        paths.append(request.url.path)
        if len(paths) == 1:
            return httpx.Response(429)
        return httpx.Response(200, json={"list": [{"dt": identifier, "main": {"temp": -5.75}}]})

    reference = ConnectionRef("openweathermap", "openweathermap")
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(reply)) as http_client:
        connection = new_connection(Client(Config(), credentials, http_client), reference)
        flow = ForecastFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"openweathermap-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, WeatherInput(0.0, 0.0, "metric"))
                result = await client.wait_for_flow(flow_id, timedelta(seconds=40))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                (entry,) = result.single_output(ForecastOutput).entries
                assert (entry.timestamp, entry.temperature) == (identifier, -5.75)
                assert paths == ["/data/2.5/forecast"] * 2
        finally:
            await worker.stop()
            await task
            cache.close()
