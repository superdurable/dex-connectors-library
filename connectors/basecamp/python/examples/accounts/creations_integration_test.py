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
    CreateMessageInput,
    CreateProjectInput,
    CreateScheduleEntryInput,
    CreateTodoInput,
    CreateTodoListInput,
    Credentials,
    EnrollPersonInput,
    new_connection,
)

from .create_message import CreateMessageFlow
from .create_project import CreateProjectFlow
from .create_schedule_entry import CreateScheduleEntryFlow
from .create_todo import CreateTodoFlow
from .create_todo_list import CreateTodoListFlow
from .enroll_person import EnrollPersonFlow

CONNECTION_NAME = "basecamp"


@pytest.mark.asyncio
async def test_creations(tmp_path: Path) -> None:
    """Verify bounded writes across real Dex attempts, including an application override."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/basecamp/scenarios.json",
        )
    )
    scenarios = json.loads(fixture.read_bytes())["scenarios"]
    operations = [
        "createProject",
        "createTodoList",
        "createTodo",
        "createMessage",
        "createScheduleEntry",
        "enrollPerson",
    ]
    cases = [
        c
        for c in scenarios
        if c["operation"] in operations
        and (
            c["name"].endswith(
                (
                    "-success",
                    "-no-subscribers",
                    "-default-subscribers",
                    "-no-participants",
                    "-default-participants",
                    "-no-notifications",
                    "-large-project",
                )
            )
            or c["name"] in ("createProject-cap-reached", "createTodo-cap-reached")
        )
    ]
    assert {c["operation"] for c in cases} == set(operations)
    exchange: dict[str, Any] = {}
    requests = 0
    exhaust_budget = False

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        assert request.method == exchange["method"] and request.url.path == exchange["path"]
        for name, values in exchange["requestHeaders"].items():
            assert request.headers[name] == values[0]
        assert "Idempotency-Key" not in request.headers
        assert (json.loads(request.content) if request.content else None) == exchange.get("requestBody")
        if exhaust_budget:
            return httpx.Response(500)
        if requests == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange.get("body", "").encode())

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
        bindings = {
            "createProject": (CreateProjectFlow(connection, max_sends=2), CreateProjectInput),
            "createTodoList": (CreateTodoListFlow(connection), CreateTodoListInput),
            "createTodo": (CreateTodoFlow(connection), CreateTodoInput),
            "createMessage": (CreateMessageFlow(connection), CreateMessageInput),
            "createScheduleEntry": (CreateScheduleEntryFlow(connection), CreateScheduleEntryInput),
            "enrollPerson": (EnrollPersonFlow(connection), EnrollPersonInput),
        }
        registry = dex.Registry([flow for flow, _ in bindings.values()], allow_async_handlers=True)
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
                    flow, model = bindings[case["operation"]]
                    exhaust_budget = case["name"].endswith("-cap-reached")
                    flow_id = "basecamp-create-py-" + uuid4().hex
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(inputs))
                    await client.start_flow(flow, flow_id, dex.CodecRegistry().resolve(model).decode(payload))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
                    if exhaust_budget:
                        assert result.status == dex.FlowStatus.FAILED, result.error_message
                        assert "uncertain" in result.error_message.lower()
                        assert requests == (2 if case["operation"] == "createProject" else 3)
                        continue
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(dict[str, Any]) == case["expected"]["output"]
                    assert requests == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
