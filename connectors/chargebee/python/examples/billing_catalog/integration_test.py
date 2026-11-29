# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise each list, optional empty result and lookup across real Dex Worker boundaries."""

import asyncio
import os
from dataclasses import asdict
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors import chargebee

from .customer import InspectCustomerFlow
from .event import InspectEventFlow
from .invoice import InspectInvoiceFlow
from .subscription import InspectSubscriptionFlow


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "resource,flow_type,selection,record,detail,expected",
    [
        (
            "subscription",
            InspectSubscriptionFlow,
            chargebee.ListSubscriptionsInput,
            chargebee.SubscriptionStatus,
            {"currency_code": "USD", "status": "active"},
            {"currency_code": "USD", "status": "active"},
        ),
        (
            "customer",
            InspectCustomerFlow,
            chargebee.ListCustomersInput,
            chargebee.CustomerIdentity,
            {"email": "owner@example.com"},
            {"email": "owner@example.com"},
        ),
        (
            "invoice",
            InspectInvoiceFlow,
            chargebee.ListInvoicesInput,
            chargebee.InvoiceStatus,
            {"currency_code": "USD", "status": "paid", "total": -(1 << 63)},
            {"currency_code": "USD", "status": "paid", "total": -(1 << 63)},
        ),
        (
            "event",
            InspectEventFlow,
            chargebee.ListEventsInput,
            chargebee.EventSummary,
            {"event_type": "invoice_generated", "occurred_at": (1 << 63) - 1},
            {"event_type": "invoice_generated", "occurred_at": (1 << 63) - 1},
        ),
    ],
)
async def test_inspect_page(tmp_path: Path, resource, flow_type, selection, record, detail, expected) -> None:
    """Retry the same cursor, persist exact metadata, and avoid lookups on an empty page."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    path = f"/api/{resource}s"
    requests = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.headers["Authorization"] == "Basic c2FtcGxlLWNoYXJnZWJlZS1hcGktdG9rZW46"
        assert request.method == "GET"
        item = {"id": "example-1", **detail, "billing_address": "excluded"}
        if len(requests) == 1:
            return httpx.Response(503)
        if request.url.path == path:
            if request.url.params.get("offset") == "reflected":
                return httpx.Response(200, json={"list": [], "next_offset": "sample-chargebee-api-token"})
            if "offset" not in request.url.params:
                return httpx.Response(200, json={"list": []})
            assert dict(request.url.params) == {"limit": "1", "offset": "next +~"}
            return httpx.Response(200, json={"list": [{resource: item}], "next_offset": "later"})
        assert request.url.path == path + "/example-1"
        return httpx.Response(200, json={resource: item})

    ref = ConnectionRef("chargebee", "chargebee")
    credentials = chargebee.Credentials(SecretString("sample-chargebee-api-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
        provider = chargebee.Client(
            chargebee.Config(base_url="https://fixture.chargebee.com/api"),
            StaticCredentialProvider({ref: credentials}),
            http,
        )
        connection = chargebee.new_connection(provider, ref)
        flow = flow_type(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        serving = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = "chargebee-python-" + uuid4().hex
                await client.start_flow(flow, flow_id, selection(limit=1, offset="next +~"))
                result = await client.wait_for_flow(flow_id, timedelta(seconds=40))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert asdict(result.single_output(record)) == {"id": "example-1", **expected}
                assert [r.url.path for r in requests] == [path, path, path + "/example-1"]
                empty_id = "chargebee-empty-" + uuid4().hex
                await client.start_flow(flow, empty_id, selection())
                empty = await client.wait_for_flow(empty_id, timedelta(seconds=40))
                assert empty.status == dex.FlowStatus.COMPLETED, empty.error_message
                assert len(requests) == 4 and requests[-1].url.path == path
                rejected_id = "chargebee-rejected-" + uuid4().hex
                await client.start_flow(flow, rejected_id, selection(offset="reflected"))
                rejected = await client.wait_for_flow(rejected_id, timedelta(seconds=40))
                assert rejected.status == dex.FlowStatus.FAILED
                assert rejected.error_message and "defect" in rejected.error_message
                assert "sample-chargebee-api-token" not in rejected.error_message
                assert len(requests) == 5

        finally:
            await worker.stop()
            await serving
            cache.close()
            await connection.aclose()
