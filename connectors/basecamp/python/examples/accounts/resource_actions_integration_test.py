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

from .resource_actions import CONNECTION_NAME, ResourceActionFlow, ResourceActionRequest


@pytest.mark.asyncio
async def test_resource_actions(tmp_path: Path) -> None:
    """Verify all resource actions retry a temporary refusal and return the recorded acknowledgement."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/basecamp/scenarios.json",
        )
    )
    operations = [
        "archiveProject",
        "unarchiveProject",
        "trashProject",
        "pinMessage",
        "unpinMessage",
        "trashMessage",
        "completeTodo",
        "uncompleteTodo",
        "trashTodo",
        "trashTodoList",
        "trashScheduleEntry",
        "repositionTodo",
        "repositionTodoList",
    ]
    cases = [
        c
        for c in json.loads(fixture.read_bytes())["scenarios"]
        if c["operation"] in operations
        and c["name"] in {c["operation"] + "-success", c["operation"] + "-maximum-position"}
    ]
    assert {c["operation"] for c in cases} == set(operations)
    exchange: dict[str, Any] = {}
    requests = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        assert request.method == exchange["method"] and request.url.path == exchange["path"]
        for name, values in exchange["requestHeaders"].items():
            assert request.headers[name] == values[0]
        assert "Idempotency-Key" not in request.headers
        assert (json.loads(request.content) if request.content else None) == exchange.get("requestBody")
        return httpx.Response(503 if requests == 1 else 204)

    reference = ConnectionRef("basecamp", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("test-basecamp-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(api_base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ResourceActionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for case in cases:
                    exchange = case["exchanges"][0]
                    requests = 0
                    inputs = case["input"]
                    resource = next(
                        value
                        for key, value in inputs.items()
                        if key not in {"accountId", "position", "parentId"}
                    )
                    flow_id = f"basecamp-action-python-{uuid4().hex}"
                    await client.start_flow(
                        flow,
                        flow_id,
                        ResourceActionRequest(
                            case["operation"],
                            inputs["accountId"],
                            resource,
                            str(inputs.get("position", "")),
                            inputs.get("parentId", ""),
                        ),
                    )
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(dict[str, Any]) == case["expected"]["output"]
                    assert requests == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
