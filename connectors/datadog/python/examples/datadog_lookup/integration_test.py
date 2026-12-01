# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Datadog monitor examples through a real Dex Worker."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.datadog import (
    Client,
    Config,
    CreateMonitorInput,
    Credentials,
    DeletedMonitor,
    DeleteMonitorInput,
    GetMonitorInput,
    Monitor,
    UpdateMonitorInput,
    new_connection,
)

from .management import (
    CONNECTION_NAME,
    CreateMonitorFlow,
    DeleteMonitorFlow,
    GetMonitorFlow,
    UpdateMonitorFlow,
)


async def test_known_monitor_is_recovered_without_a_second_post(tmp_path: Path) -> None:
    """Act on a monitor ID restored from a real Dex attempt checkpoint."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[str] = []
    monitor = {"id": 42, "name": "Dex test", "type": "metric alert", "overall_state": "OK"}
    query = "avg(last_5m):avg:system.cpu.user{*} > 90"

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["DD-API-KEY"] == "test-apikey"
        assert request.headers["DD-APPLICATION-KEY"] == "test-applicationkey"
        method = request.method
        requests.append(method)
        if method == "POST":
            assert request.url.path == "/api/v1/monitor"
            assert json.loads(request.content) == {
                "name": "Dex test",
                "type": "metric alert",
                "query": query,
                "message": "Test monitor",
            }
            return httpx.Response(200, json={"id": 42})
        assert request.url.path == "/api/v1/monitor/42"
        if method == "GET":
            return httpx.Response(503) if requests.count("GET") == 1 else httpx.Response(200, json=monitor)
        if method == "PUT":
            assert json.loads(request.content) == {"message": ""}
            return httpx.Response(200, json=monitor)
        assert method == "DELETE"
        return httpx.Response(200, json={"deleted_monitor_id": 42})

    reference = ConnectionRef("datadog", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-apikey"), SecretString("test-applicationkey"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as transport:
        connection = new_connection(
            Client(
                Config(base_url="http://127.0.0.1:12345"),
                StaticCredentialProvider({reference: credentials}),
                transport,
            ),
            reference,
        )
        create = CreateMonitorFlow(connection)
        lookup = GetMonitorFlow(connection)
        update = UpdateMonitorFlow(connection)
        delete = DeleteMonitorFlow(connection)
        registry = dex.Registry([create, lookup, update, delete], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                create_id = f"datadog-create-python-{uuid4().hex}"
                await client.start_flow(
                    create, create_id, CreateMonitorInput("Dex test", query, "Test monitor")
                )
                created = await client.wait_for_flow(create_id, timedelta(seconds=25))
                assert created.status == dex.FlowStatus.COMPLETED, created.error_message
                assert created.single_output(Monitor).id == 42
                lookup_id = f"datadog-get-python-{uuid4().hex}"
                await client.start_flow(lookup, lookup_id, GetMonitorInput(42))
                found = await client.wait_for_flow(lookup_id, timedelta(seconds=25))
                assert found.status == dex.FlowStatus.COMPLETED, found.error_message
                assert found.single_output(Monitor).name == "Dex test"
                update_id = f"datadog-update-python-{uuid4().hex}"
                await client.start_flow(update, update_id, UpdateMonitorInput(42, message=""))
                updated = await client.wait_for_flow(update_id, timedelta(seconds=25))
                assert updated.status == dex.FlowStatus.COMPLETED, updated.error_message
                assert updated.single_output(Monitor).id == 42
                delete_id = f"datadog-delete-python-{uuid4().hex}"
                await client.start_flow(delete, delete_id, DeleteMonitorInput(42))
                deleted = await client.wait_for_flow(delete_id, timedelta(seconds=25))
                assert deleted.status == dex.FlowStatus.COMPLETED, deleted.error_message
                assert deleted.single_output(DeletedMonitor).monitor_id == 42
                assert requests == ["POST", "GET", "GET", "GET", "PUT", "DELETE"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
