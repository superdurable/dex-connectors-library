# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Google Contacts Python Flow."""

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

from dex_connectors.google_contacts import (
    Client,
    Config,
    ContactsPage,
    Credentials,
    DeletedContact,
    GetContactInput,
    ListContactsInput,
    new_connection,
)

from .flow import CONNECTION_NAME, ContactsFlow
from .maintenance import ContactMaintenanceFlow


@pytest.mark.asyncio
async def test_contacts_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    maintenance_requests: list[tuple[str, str]] = []
    has_updated = False

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal has_updated
        assert request.headers["Authorization"] == "Bearer synthetic-contacts-token"
        if request.url.path.startswith("/v1/people/c123"):
            maintenance_requests.append((request.method, request.url.path))
            if request.method == "GET":
                names = (
                    [{"givenName": "Dex Example", "familyName": "Updated"}]
                    if has_updated
                    else [{"givenName": "Before"}]
                )
                return httpx.Response(
                    200,
                    json={
                        "resourceName": "people/c123",
                        "names": names,
                        "metadata": {"sources": [{"type": "CONTACT", "etag": "source-etag"}]},
                    },
                )
            if request.method == "PATCH":
                payload = json.loads(request.content)
                assert payload["metadata"]["sources"] == [{"type": "CONTACT", "etag": "source-etag"}]
                assert payload["names"] == [{"givenName": "Dex Example", "familyName": "Updated"}]
                assert payload["emailAddresses"] == []
                has_updated = True
                return httpx.Response(412, json={})
            assert request.method == "DELETE"
            return httpx.Response(
                404, json={"error": {"code": 404, "message": "Contact not found", "status": "NOT_FOUND"}}
            )
        assert request.url.path == "/v1/people/me/connections"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "connections": [
                    {"resourceName": "people/c123", "names": [{"displayName": "Example Contact"}]}
                ],
            },
        )

    reference = ConnectionRef("google-contacts", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-contacts-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ContactsFlow(connection)
        maintenance = ContactMaintenanceFlow(connection)
        registry = dex.Registry([flow, maintenance], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google-contacts-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListContactsInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ContactsPage).contacts[0].resource_name == "people/c123"
                assert len(requests) == 2

                maintenance_id = f"google-contact-maintenance-python-{uuid4().hex}"
                await client.start_flow(maintenance, maintenance_id, GetContactInput("people/c123"))
                completed = await asyncio.wait_for(
                    client.wait_for_flow(maintenance_id, timedelta(seconds=25)), 30
                )
                assert completed.status == dex.FlowStatus.COMPLETED, completed.error_message
                assert completed.single_output(DeletedContact).resource_name == "people/c123"
                assert maintenance_requests == [
                    ("GET", "/v1/people/c123"),
                    ("PATCH", "/v1/people/c123:updateContact"),
                    ("GET", "/v1/people/c123"),
                    ("DELETE", "/v1/people/c123:deleteContact"),
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
