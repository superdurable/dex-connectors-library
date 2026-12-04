# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Azure DevOps Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.microsoft_azure_devops import (
    Client,
    Config,
    Credentials,
    WorkItemIDs,
    new_connection,
)

from .flow import CONNECTION_NAME, WorkItemQueryFlow, WorkItemQueryRequest


@pytest.mark.asyncio
async def test_work_item_query_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Basic OnN5bnRoZXRpYy1hcGkta2V5"
        assert request.url.path == "/example/Team A/_apis/wit/wiql"
        assert request.url.query == b"%24top=20&api-version=7.1"
        assert request.method == "POST"
        assert json.loads(request.content) == {"query": "SELECT [System.Id] FROM WorkItems"}
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={"queryType": "flat", "workItems": [{"id": 144}, {"id": 7}]},
        )

    reference = ConnectionRef("azure-devops", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/example"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = WorkItemQueryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"azure-devops-python-{uuid4().hex}"
                await client.start_flow(
                    flow,
                    flow_id,
                    WorkItemQueryRequest(project="Team A", wiql="SELECT [System.Id] FROM WorkItems"),
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(WorkItemIDs).ids == (144, 7)
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
