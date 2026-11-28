# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the ActiveCampaign Python Flow."""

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

from dex_connectors.activecampaign import (
    Client,
    Config,
    ContactsPage,
    Credentials,
    ListContactsInput,
    new_connection,
)

from .account_inspection import AccountInspection, AccountInspectionFlow, AccountPageSelection
from .deal_note_inspection import DealNoteInspection, DealNoteInspectionFlow, DealNotePageSelection
from .flow import CONNECTION_NAME, ContactInspectionFlow
from .list_inspection import ListInspection, ListInspectionFlow, ListPageSelection
from .tag_inspection import TagInspection, TagInspectionFlow, TagPageSelection


@pytest.mark.asyncio
async def test_contact_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "contacts": [
                    {"id": "68", "email": "ada@example.com", "firstName": "Ada", "lastName": "Lovelace"}
                ],
                "meta": {"total": "1"},
            },
        )

    reference = ConnectionRef("activecampaign", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/3"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ContactInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"activecampaign-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListContactsInput(offset=0, limit=20))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ContactsPage).contacts[0].id == "68"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("resource", "flow_type", "selection", "result_type"),
    [
        ("Account", AccountInspectionFlow, AccountPageSelection(offset=2, limit=3), AccountInspection),
        ("Tag", TagInspectionFlow, TagPageSelection(offset=2, limit=3), TagInspection),
        ("List", ListInspectionFlow, ListPageSelection(offset=2, limit=3), ListInspection),
        (
            "DealNote",
            DealNoteInspectionFlow,
            DealNotePageSelection(deal_id="46", offset=2, limit=3),
            DealNoteInspection,
        ),
    ],
)
async def test_page_and_detail_through_dex(tmp_path, resource, flow_type, selection, result_type):
    """Retry only the detail Step and complete an empty page without dispatching a detail read."""
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/activecampaign/scenarios.json",
        )
    )
    recordings = {s["name"]: s for s in json.loads(fixture.read_text())["scenarios"]}
    page = recordings[f"list{resource}s-success"]["exchanges"][0]
    detail = recordings[f"get{resource}-success"]
    calls = []
    empty_page = False

    def answer(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        assert request.headers["Api-Token"] == "synthetic-api-key"
        if request.url.path == "/api/3" + page["path"]:
            assert dict(request.url.params) == {k: v[0] for k, v in page["query"].items()}
            body = json.loads(page["body"])
            if empty_page:
                body[page["path"].lstrip("/")] = []
            return httpx.Response(200, json=body)
        assert request.url.path == "/api/3" + detail["exchanges"][0]["path"]
        return httpx.Response(503 if len(calls) == 2 else 200, content=detail["exchanges"][0]["body"])

    reference = ConnectionRef("activecampaign", CONNECTION_NAME)
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/3"),
            StaticCredentialProvider({reference: Credentials(SecretString("synthetic-api-key"))}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = flow_type(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for empty_page in (False, True):
                    calls.clear()
                    flow_id = f"activecampaign-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, selection)
                    outcome = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
                    assert outcome.status == dex.FlowStatus.COMPLETED, outcome.error_message
                    record = outcome.single_output(result_type).record
                    if empty_page:
                        assert record is None
                        assert calls == ["/api/3" + page["path"]]
                    else:
                        assert (
                            json.loads(dex.CodecRegistry().resolve(type(record)).encode(record).data)
                            == detail["expected"]["output"]
                        )
                        assert (
                            calls
                            == ["/api/3" + page["path"]] + ["/api/3" + detail["exchanges"][0]["path"]] * 2
                        )
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
