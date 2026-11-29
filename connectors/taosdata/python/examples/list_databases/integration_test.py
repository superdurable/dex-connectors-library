# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the taosdata Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.taosdata import (
    ListDatabasesInput,
    ListDatabasesOutput,
    new_project_connection,
)

from .flow import CONNECTION_NAME, ListDatabasesFlow


@pytest.mark.asyncio
async def test_list_databases_through_dex(tmp_path: Path) -> None:
    """Run the checked-in Flow across Worker, Client, and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    responses = [
        (503, ""),
        (
            200,
            '{"code":0,"column_meta":[["name","VARCHAR",64],["ntables","BIGINT",8],["status","VARCHAR",10]],"data":[["information_schema",16,"ready"]],"rows":1}',
        ),
    ]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        status, body = responses[len(requests) - 1]
        return httpx.Response(status, content=body.encode())

    path = tmp_path / "connections.json"
    path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "taosdata",
                        "connectionName": CONNECTION_NAME,
                        "provider": "taosdata",
                        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/taosdata/go",
                        "configuration": {"timeout": 10000000000, "maxResponseBytes": 1048576},
                        "credentials": {
                            "cloud_url": "https://gw.us-central-1.gcp.cloud.tdengine.com",
                            "cloud_token": "sample+token",
                        },
                    }
                ],
            }
        )
    )
    path.chmod(0o600)
    project = await load_from_environment({"DEX_CONNECTOR_CONFIG_FILE": str(path)})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_project_connection(project, CONNECTION_NAME, http_client)
        flow = ListDatabasesFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"taosdata-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListDatabasesInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(ListDatabasesOutput)
                assert len(output.databases) == 1
                assert len(requests) == 2
                assert all(
                    request.url
                    == httpx.URL(
                        "https://gw.us-central-1.gcp.cloud.tdengine.com/rest/sql?token=sample%2Btoken"
                    )
                    for request in requests
                )
                assert all(
                    request.content == b"select name, ntables, status from information_schema.ins_databases;"
                    for request in requests
                )
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()
