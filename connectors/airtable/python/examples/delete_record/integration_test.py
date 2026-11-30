# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the record deletion Flow through a real Dex Worker and Client."""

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

from dex_connectors.airtable import DeletedRecord, new_project_connection

from .flow import CONNECTION_NAME, DeleteRecordFlow
from .start import start_delete_record


@pytest.mark.asyncio
async def test_delete_record_retries_before_confirmation_in_real_dex(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Verify retry and completion across the Dex boundary."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "DELETE"
        assert request.url.path == "/v0/appRefundBase0001/tblPolicies000001/recPolicyStandard"
        assert not request.content
        if len(requests) == 1:
            return httpx.Response(503, json={"error": {"type": "SERVICE_UNAVAILABLE"}})
        return httpx.Response(200, json={"id": "recPolicyStandard", "deleted": True})

    connections_path = tmp_path / "connections.json"
    connections_path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "airtable",
                        "connectionName": CONNECTION_NAME,
                        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/airtable",
                        "provider": "airtable",
                        "authMethodId": "api-key-only",
                        "configuration": {"endpoint": "http://127.0.0.1:22080"},
                        "credentials": {"personal_access_token": "patTEST.token"},
                    }
                ],
                "triggerBindings": [],
            }
        )
    )
    connections_path.chmod(0o600)
    monkeypatch.setenv("DEX_CONNECTOR_CONFIG_FILE", str(connections_path))

    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as provider_http_client:
        project = await load_from_environment()
        connection = new_project_connection(project, CONNECTION_NAME, provider_http_client)
        flow = DeleteRecordFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                successful_id = f"airtable-python-delete-{uuid4().hex}"
                await start_delete_record(successful_id, Path(__file__).with_name("sample-input.json"))
                successful = await asyncio.wait_for(
                    client.wait_for_flow(successful_id, timedelta(seconds=20)), 30
                )
                assert successful.status == dex.FlowStatus.COMPLETED, successful.error_message
                assert successful.single_output(DeletedRecord).record_id == "recPolicyStandard"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()
