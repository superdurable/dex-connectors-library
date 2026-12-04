# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Wrike Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.wrike import (
    Client,
    Config,
    Credentials,
    GetTaskInput,
    ListTasksInput,
    TaskPage,
    TaskStatus,
    new_connection,
)

from .flow import CONNECTION_NAME, TaskInspectionFlow
from .lifecycle import TaskLifecycleFlow, TaskLifecycleRequest, TaskListingFlow


@pytest.mark.asyncio
async def test_task_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    management_requests: list[httpx.Request] = []
    task = {"id": "IEAAAABC", "title": "Example task", "status": "Active", "description": "fixture only"}

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer sample-wrike-api-token"
        if request.method != "GET" or request.url.path.startswith("/api/folders/"):
            management_requests.append(request)
            if request.method == "GET":
                assert request.url.path == "/api/folders/IEAFOLDER/tasks"
                assert request.url.params["pageSize"] == "2"
                return httpx.Response(200, json={"kind": "tasks", "data": [task], "nextPageToken": "next=="})
            if request.method == "POST":
                assert request.url.path == "/api/folders/IEAFOLDER/tasks"
                assert request.url.params["title"] == "Example task"
                if len(management_requests) == 2:
                    return httpx.Response(503)
                return httpx.Response(200, json={"kind": "tasks", "data": [task]})
            assert request.url.path == "/api/tasks/IEAAAABC"
            if request.method == "PUT":
                assert request.url.params["title"] == "Renamed"
            else:
                assert request.method == "DELETE"
            return httpx.Response(200, json={"kind": "tasks", "data": [{**task, "title": "Renamed"}]})
        requests.append(request)
        assert request.url.path == "/api/tasks/IEAAAABC"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "kind": "tasks",
                "data": [
                    {
                        "id": "IEAAAABC",
                        "status": "Active",
                        "title": "Example task",
                    }
                ],
            },
        )

    reference = ConnectionRef("wrike", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-wrike-api-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = TaskInspectionFlow(connection)
        listing = TaskListingFlow(connection)
        lifecycle = TaskLifecycleFlow(connection)
        registry = dex.Registry([flow, listing, lifecycle], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"wrike-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetTaskInput(task_id="IEAAAABC"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(TaskStatus).id == "IEAAAABC"
                assert result.single_output(TaskStatus).status == "Active"
                assert len(requests) == 2

                listing_id = f"wrike-python-listing-{uuid4().hex}"
                await client.start_flow(
                    listing, listing_id, ListTasksInput(folder_id="IEAFOLDER", page_size=2)
                )
                listed = await asyncio.wait_for(client.wait_for_flow(listing_id, timedelta(seconds=25)), 30)
                assert listed.status == dex.FlowStatus.COMPLETED, listed.error_message
                assert listed.single_output(TaskPage) == TaskPage(
                    (TaskStatus("IEAAAABC", "Example task", "Active"),), "next=="
                )

                lifecycle_id = f"wrike-python-lifecycle-{uuid4().hex}"
                await client.start_flow(
                    lifecycle, lifecycle_id, TaskLifecycleRequest("IEAFOLDER", "Example task", "Renamed")
                )
                completed = await asyncio.wait_for(
                    client.wait_for_flow(lifecycle_id, timedelta(seconds=25)), 30
                )
                assert completed.status == dex.FlowStatus.COMPLETED, completed.error_message
                assert completed.single_output(TaskStatus) == TaskStatus("IEAAAABC", "Renamed", "Active")
                assert [request.method for request in management_requests] == [
                    "GET",
                    "POST",
                    "POST",
                    "PUT",
                    "DELETE",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
