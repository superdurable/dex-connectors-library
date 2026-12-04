# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Heap Python Flow."""

import asyncio
import json
import os
import re
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.heap import (
    AccountPropertiesResult,
    EventTracked,
    SetAccountPropertiesInput,
    SetUserPropertiesInput,
    TrackEventInput,
    UserPropertiesResult,
    new_project_connection,
)

from .account_properties import AccountPropertiesFlow
from .event import EventFlow
from .flow import CONNECTION_NAME, UserPropertiesFlow


@pytest.mark.asyncio
async def test_heap_writes_retry_without_duplicating_events(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        attempts = sum(prior.url.path == request.url.path for prior in requests)
        return httpx.Response(503 if attempts % 2 else 200)

    path = tmp_path / "connections.json"
    path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "heap",
                        "connectionName": CONNECTION_NAME,
                        "provider": "heap",
                        "credentials": {},
                        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/heap/go",
                        "configuration": {"appId": "12345", "baseUrl": "http://127.0.0.1:12345"},
                    }
                ],
            }
        )
    )
    path.chmod(0o600)
    project = await load_from_environment({"DEX_CONNECTOR_CONFIG_FILE": str(path)})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_project_connection(project, CONNECTION_NAME, http_client)
        user = UserPropertiesFlow(connection)
        account = AccountPropertiesFlow(connection)
        event = EventFlow(connection)
        registry = dex.Registry([user, account, event], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, request, output in [
                    (user, SetUserPropertiesInput("member-1", {"Plan": "Pro"}), UserPropertiesResult),
                    (
                        account,
                        SetAccountPropertiesInput("account-1", {"Plan": "Pro"}),
                        AccountPropertiesResult,
                    ),
                    (event, TrackEventInput("member-1", "Upgraded"), EventTracked),
                    (event, TrackEventInput("member-1", "Upgraded"), EventTracked),
                ]:
                    flow_id = f"heap-python-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, request)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(output).accepted

                assert [request.url.path for request in requests] == (
                    ["/api/add_user_properties"] * 2
                    + ["/api/add_account_properties"] * 2
                    + ["/api/track"] * 4
                )
                payloads = [json.loads(request.content) for request in requests]
                for first, retry in zip(payloads[::2], payloads[1::2], strict=True):
                    assert first == retry
                assert payloads[0] == {
                    "app_id": "12345",
                    "identity": "member-1",
                    "properties": {"Plan": "Pro"},
                }
                assert payloads[2] == {
                    "app_id": "12345",
                    "account_id": "account-1",
                    "properties": {"Plan": "Pro"},
                }
                for recorded in (payloads[4], payloads[6]):
                    key = recorded["idempotency_key"]
                    assert re.fullmatch(r"[0-9a-f]{64}", key)
                    assert recorded == {
                        "app_id": "12345",
                        "identity": "member-1",
                        "event": "Upgraded",
                        "idempotency_key": key,
                    }
                assert payloads[4]["idempotency_key"] != payloads[6]["idempotency_key"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()
