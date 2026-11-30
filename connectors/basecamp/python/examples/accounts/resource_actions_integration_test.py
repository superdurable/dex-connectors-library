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
    UpdateScheduleEntryInput,
    UpdateTodoInput,
    new_connection,
)

from .resource_actions import CONNECTION_NAME, ResourceActionFlow, ResourceActionRequest
from .update_schedule_entry import UpdateScheduleEntryFlow
from .update_todo import UpdateTodoFlow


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
        "updateTodo",
        "updateScheduleEntry",
        "updateProject",
        "updateTodoList",
        "updateMessage",
        "publishMessage",
        "grantProjectAccess",
        "revokeProjectAccess",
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
        and c["name"]
        in {
            c["operation"] + "-success",
            c["operation"] + "-maximum-position",
            c["operation"] + "-large-person",
            c["operation"] + "-clear-lists",
            c["operation"] + "-preserve-people",
            c["operation"] + "-full-record",
        }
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
        flow = ResourceActionFlow(connection)
        todo = UpdateTodoFlow(connection)
        entry = UpdateScheduleEntryFlow(connection)
        registry = dex.Registry([flow, todo, entry], allow_async_handlers=True)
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
                        inputs[key]
                        for key in ("projectId", "messageId", "todoId", "todoListId", "entryId")
                        if key in inputs
                    )
                    flow_id = f"basecamp-action-python-{uuid4().hex}"
                    if case["operation"] in {"updateTodo", "updateScheduleEntry"}:
                        payload = dex.Value(dex.WireKind.JSON, json.dumps(inputs))
                        if case["operation"] == "updateTodo":
                            await client.start_flow(
                                todo, flow_id, dex.CodecRegistry().resolve(UpdateTodoInput).decode(payload)
                            )
                        else:
                            await client.start_flow(
                                entry,
                                flow_id,
                                dex.CodecRegistry().resolve(UpdateScheduleEntryInput).decode(payload),
                            )
                    else:
                        await client.start_flow(
                            flow,
                            flow_id,
                            ResourceActionRequest(
                                case["operation"],
                                inputs["accountId"],
                                resource,
                                str(inputs.get("position", "")),
                                inputs.get("parentId", ""),
                                person_id=inputs.get("personId", ""),
                                name=inputs.get("name", ""),
                                description=inputs.get("description", ""),
                                subject=inputs.get("subject", ""),
                                content=inputs.get("content", ""),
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
