# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Amplitude Python Flow."""

import asyncio
import os
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.amplitude import (
    ActiveUserCounts,
    ActiveUserCountsInput,
    ChartResult,
    Client,
    Config,
    Connection,
    Credentials,
    GetUserActivityInput,
    IdentifiedUser,
    IdentifyUserInput,
    QueryChartInput,
    SearchUsersInput,
    TrackedEvent,
    TrackEventInput,
    UnsetUserPropertyInput,
    UserActivity,
    UserSearchPage,
    new_connection,
)

from .flow import CONNECTION_NAME, UserSearchFlow
from .operations import (
    GetActiveUserCountsFlow,
    GetUserActivityFlow,
    IdentifyUserFlow,
    QueryChartFlow,
    TrackEventFlow,
    UnsetUserPropertyFlow,
)


@pytest.mark.asyncio
async def test_user_search_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/api/2/usersearch"
        assert request.headers["Authorization"].startswith("Basic ")
        assert request.url.params["user"] == "example-user"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "matches": [{"user_id": "example-user", "amplitude_id": 12345}],
                "type": "match_user_or_device_id",
            },
        )

    reference = ConnectionRef("amplitude", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("sample-amplitude-api-key"), SecretString("sample-amplitude-secret-key")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = UserSearchFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"amplitude-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, SearchUsersInput(user="example-user"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(UserSearchPage).user == "example-user"
                assert result.single_output(UserSearchPage).user_ids == ("example-user",)
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.parametrize(
    ("flow_factory", "flow_input", "path", "response_body", "output"),
    [
        (
            QueryChartFlow,
            QueryChartInput("chart1"),
            "/api/3/chart/chart1/query",
            {"data": {"series": [[8]]}},
            ChartResult("chart1", '{"series":[[8]]}'),
        ),
        (
            GetActiveUserCountsFlow,
            ActiveUserCountsInput("20261101", "20261101"),
            "/api/2/users",
            {"data": {"xValues": ["2026-11-01"], "series": [[8]]}},
            ActiveUserCounts("20261101", "20261101", "active", 1, ("2026-11-01",), ((8,),)),
        ),
        (
            GetUserActivityFlow,
            GetUserActivityInput("123"),
            "/api/2/useractivity",
            {"userData": {"user_id": "example-user", "num_events": 2}, "events": [{"event_type": "view"}]},
            UserActivity("123", "example-user", 2, 0, 1, ("view",)),
        ),
        (
            TrackEventFlow,
            TrackEventInput("example-user", "view"),
            "/2/httpapi",
            {"code": 200, "events_ingested": 1},
            TrackedEvent("example-user", "view", ""),
        ),
        (
            IdentifyUserFlow,
            IdentifyUserInput("example-user", "plan", "pro"),
            "/identify",
            {"code": 200},
            IdentifiedUser("example-user", "plan"),
        ),
        (
            UnsetUserPropertyFlow,
            UnsetUserPropertyInput("example-user", "oldPlan"),
            "/identify",
            {"code": 200},
            IdentifiedUser("example-user", "oldPlan"),
        ),
    ],
)
async def test_operation_flow(
    tmp_path: Path,
    flow_factory: Callable[[Connection], dex.Flow[Any]],
    flow_input: object,
    path: str,
    response_body: dict[str, object],
    output: object,
) -> None:
    """Run the example through Dex and verify event deduplication across retries."""
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.url.path == path
        requests.append(request)
        if isinstance(output, TrackedEvent) and len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(200, json=response_body)

    reference = ConnectionRef("amplitude", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("sample-amplitude-api-key"), SecretString("sample-amplitude-secret-key")
    )
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = flow_factory(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"amplitude-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, flow_input)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                actual = result.single_output(type(output))
                if isinstance(output, TrackedEvent):
                    assert isinstance(actual, TrackedEvent)
                    assert len(requests) == 2
                    assert requests[0].content == requests[1].content
                    assert actual.insert_id
                    assert actual == TrackedEvent(output.user_id, output.event_type, actual.insert_id)
                else:
                    assert len(requests) == 1
                    assert actual == output
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
