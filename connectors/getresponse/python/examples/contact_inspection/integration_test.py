# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the GetResponse Python Flow."""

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

from dex_connectors.getresponse import (
    Client,
    Config,
    ContactsPage,
    CreateContactInput,
    CreateContactOutput,
    Credentials,
    DeleteContactOutput,
    ListContactsInput,
    UpdateContactInput,
    new_connection,
)

from .contact_writes import ContactMaintenanceFlow, QueueContactFlow
from .flow import CONNECTION_NAME, ContactInspectionFlow


@pytest.mark.asyncio
async def test_contact_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    creation_requests: list[httpx.Request] = []
    maintenance_requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["X-Auth-Token"] == "api-key synthetic-api-key"
        if request.method == "POST" and request.url.path == "/v3/contacts":
            creation_requests.append(request)
            return httpx.Response(503 if len(creation_requests) == 1 else 202)
        if request.url.path == "/v3/contacts/abc123":
            maintenance_requests.append(request)
            if request.method == "DELETE":
                return httpx.Response(204)
            assert request.method == "POST"
            if len(maintenance_requests) == 1:
                return httpx.Response(200, json={"contactId": "wrong456", "email": "ada@example.com"})
            return httpx.Response(
                200, json={"contactId": "abc123", "email": "ada@example.com", "name": "Dex example"}
            )
        assert request.url.path == "/v3/contacts"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json=[{"contactId": "abc123", "email": "ada@example.com", "name": "Ada Lovelace"}],
        )

    reference = ConnectionRef("getresponse", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v3"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ContactInspectionFlow(connection)
        queue = QueueContactFlow(connection)
        maintenance = ContactMaintenanceFlow(connection)
        registry = dex.Registry([flow, queue, maintenance], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"getresponse-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListContactsInput(page=1, per_page=20))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ContactsPage).contacts[0].contact_id == "abc123"
                assert len(requests) == 2

                create_id = f"getresponse-python-queue-{uuid4().hex}"
                await client.start_flow(
                    queue, create_id, CreateContactInput("ada@example.com", "list123", "Ada")
                )
                accepted = await asyncio.wait_for(client.wait_for_flow(create_id, timedelta(seconds=25)), 30)
                assert accepted.status == dex.FlowStatus.COMPLETED, accepted.error_message
                assert accepted.single_output(CreateContactOutput) == CreateContactOutput(
                    "ada@example.com", "list123"
                )
                expected_create = {
                    "email": "ada@example.com",
                    "campaign": {"campaignId": "list123"},
                    "name": "Ada",
                }
                assert [json.loads(request.content) for request in creation_requests] == [
                    expected_create,
                    expected_create,
                ]

                maintenance_id = f"getresponse-python-maintenance-{uuid4().hex}"
                await client.start_flow(
                    maintenance, maintenance_id, UpdateContactInput("abc123", name="Dex example")
                )
                deleted = await asyncio.wait_for(
                    client.wait_for_flow(maintenance_id, timedelta(seconds=25)), 30
                )
                assert deleted.status == dex.FlowStatus.COMPLETED, deleted.error_message
                assert deleted.single_output(DeleteContactOutput).contact_id == "abc123"
                assert [request.method for request in maintenance_requests] == ["POST", "POST", "DELETE"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
