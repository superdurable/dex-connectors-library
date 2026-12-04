# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker verification for the Microsoft To Do Python Flows."""

import asyncio
import json
import os
from collections import Counter
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.microsoft_todo import (
    Client,
    Config,
    Credentials,
    LinkedResource,
    LinkedResourcesPage,
    ListTaskListsInput,
    ListTasksInput,
    Task,
    TaskList,
    TaskListsPage,
    TasksPage,
    new_connection,
)

from .get_linked_resource_flow import GetLinkedResourceFlow
from .get_linked_resource_flow import Request as GetLinkedResourceRequest
from .get_task_flow import GetTaskFlow
from .get_task_flow import Request as GetTaskRequest
from .get_task_list_flow import GetTaskListFlow
from .get_task_list_flow import Request as GetTaskListRequest
from .list_linked_resources_flow import ListLinkedResourcesFlow
from .list_linked_resources_flow import Request as ListLinkedResourcesRequest
from .lists_flow import CONNECTION_NAME, TaskListsInspectionFlow
from .tasks_flow import TasksInspectionFlow


@pytest.mark.asyncio
async def test_task_inspection_retries_transient_graph_response(tmp_path: Path) -> None:
    """Run all provider Steps across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    fixture = Path(__file__).parents[6] / "conformance/connectors/microsoft/todo/scenarios.json"
    successful = {
        "/v1.0" + scenario["exchanges"][0]["path"]: scenario["exchanges"][0]
        for scenario in json.loads(fixture.read_text(encoding="utf-8"))["scenarios"]
        if scenario["expected"]["branch"] in {"listed", "retrieved"}
    }
    requests: Counter[str] = Counter()

    def answer(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        exchange = successful[path]
        assert exchange["method"] == request.method
        for name, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(name) == values
        requests[path] += 1
        if requests[path] == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("microsoft", CONNECTION_NAME)
    credentials = Credentials(
        "sample-client-id",
        SecretString("sample-client-secret"),
        SecretString("sample-access-token"),
        SecretString("sample-refresh-token"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(), StaticCredentialProvider({reference: credentials}), http_client)
        connection = new_connection(provider, reference)
        list_flow, task_flow = TaskListsInspectionFlow(connection), TasksInspectionFlow(connection)
        task_list = TaskList("sample-list-1", "Tasks")
        task = Task("sample-task-1", "Review request", "notStarted")
        resource = LinkedResource(
            "sample-resource-1", "Source item", "Example", "item-1", "https://example.com/item-1"
        )
        cases = (
            (list_flow, ListTaskListsInput(), TaskListsPage((task_list,))),
            (task_flow, ListTasksInput("sample-list-1"), TasksPage((task,))),
            (GetTaskListFlow(connection), GetTaskListRequest("sample-list-1"), task_list),
            (GetTaskFlow(connection), GetTaskRequest("sample-list-1", "sample-task-1"), task),
            (
                ListLinkedResourcesFlow(connection),
                ListLinkedResourcesRequest("sample-list-1", "sample-task-1"),
                LinkedResourcesPage((resource,)),
            ),
            (
                GetLinkedResourceFlow(connection),
                GetLinkedResourceRequest("sample-list-1", "sample-task-1", "sample-resource-1"),
                resource,
            ),
        )
        registry = dex.Registry([flow for flow, _, _ in cases], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, flow_input, expected in cases:
                    flow_id = f"todo-python-{flow.get_flow_type()}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(type(expected)) == expected
                assert requests == Counter(dict.fromkeys(successful, 2))

        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
