# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Basecamp Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.basecamp import (
    Client,
    Config,
    Credentials,
    new_connection,
)

from .resources import CONNECTION_NAME, ResourceFlow, ResourceRequest


@pytest.mark.asyncio
async def test_resource_reads(tmp_path: Path) -> None:
    """Verify each resource Query output survives a real Dex Worker round trip."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    fixture = Path(__file__).resolve().parents[5] / "conformance/connectors/basecamp/scenarios.json"
    operations = [
        "listProjects",
        "getProject",
        "listTodos",
        "getTodo",
        "listPeople",
        "listProjectPeople",
        "getPerson",
        "listTodoLists",
        "getTodoList",
        "listMessages",
        "getMessage",
        "listScheduleEntries",
        "getScheduleEntry",
    ]
    cases = [
        case
        for case in json.loads(fixture.read_bytes())["scenarios"]
        if case["operation"] in operations and case["name"] == case["operation"] + "-success"
    ]
    assert len(cases) == len(operations)
    responses = {case["exchanges"][0]["path"]: case["exchanges"][0]["body"] for case in cases}
    requests: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-basecamp-token"
        assert str(request.url).startswith("http://127.0.0.1:12345/")
        path = request.url.path
        requests.append(path)
        if path.endswith("/projects.json") and requests.count(path) == 1:
            return httpx.Response(503)
        return httpx.Response(200, content=responses[path])

    reference = ConnectionRef("basecamp", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-basecamp-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(api_base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ResourceFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:

                async def verify(case: dict[str, Any]) -> None:
                    flow_id = f"basecamp-resource-python-{uuid4().hex}"
                    inputs = case["input"]
                    resource = next((value for key, value in inputs.items() if key != "accountId"), "")
                    await client.start_flow(
                        flow, flow_id, ResourceRequest(case["operation"], inputs["accountId"], resource)
                    )
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=50)), 60)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(dict[str, Any]) == case["expected"]["output"]

                await asyncio.gather(*(verify(case) for case in cases))
                assert sorted(requests) == sorted(
                    [*responses, next(path for path in responses if path.endswith("/projects.json"))]
                )
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
