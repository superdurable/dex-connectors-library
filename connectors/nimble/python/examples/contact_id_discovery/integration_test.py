# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Nimble Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.nimble import (
    Client,
    Config,
    ContactIDsPage,
    ContactMetadata,
    ContactNote,
    ContactNotesPage,
    CreateContactInput,
    CreateContactNoteInput,
    Credentials,
    DeleteContactInput,
    DeleteContactNoteInput,
    DeletedContact,
    DeletedContactNote,
    GetContactNoteInput,
    ListContactIDsInput,
    ListContactNotesInput,
    SearchContactIDsInput,
    UpdateContactInput,
    UpdateContactNoteInput,
    new_connection,
)

from .flow import CONNECTION_NAME, ContactIDDiscoveryFlow


@pytest.mark.asyncio
async def test_contact_id_discovery_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-api-key"
        assert request.url.path == "/api/v1/contacts/ids"
        assert request.url.query == b"page=1&per_page=20"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={"meta": {"page": 1, "pages": 1,
                                                  "per_page": 20, "total": 1},
                                         "resources": ["5049fb849b85f669e40000dc"]})

    reference = ConnectionRef("nimble", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/v1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ContactIDDiscoveryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"nimble-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListContactIDsInput(page=1, per_page=20))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ContactIDsPage).ids[0] == "5049fb849b85f669e40000dc"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()

@pytest.mark.asyncio
async def test_nimble_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a create retry."""
    from .operations import (
        CreateContactFlow,
        CreateContactNoteFlow,
        DeleteContactFlow,
        DeleteContactNoteFlow,
        GetContactNoteFlow,
        ListContactNotesFlow,
        SearchContactIDsFlow,
        UpdateContactFlow,
        UpdateContactNoteFlow,
    )

    fixture_path = Path(__file__).parents[5] / "conformance/connectors/nimble/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "searchContactIDs": "searchContactIDs-success",
        "createContact": "createContact-success",
        "updateContact": "updateContact-success",
        "deleteContact": "deleteContact-success",
        "listContactNotes": "listContactNotes-success",
        "getContactNote": "getContactNote-success",
        "createContactNote": "createContactNote-success",
        "updateContactNote": "updateContactNote-success",
        "deleteContactNote": "deleteContactNote-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    create_target = ("POST", "/contact")
    received: list[tuple[str, str]] = []
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["method"], exchange["path"]] = exchange

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path.removeprefix("/api/v1"))
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        received.append(target)
        if target == create_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("nimble", CONNECTION_NAME)
    credentials = StaticCredentialProvider({
        reference: Credentials(SecretString("test-token"))
    })
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/api/v1"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (SearchContactIDsFlow(connection), SearchContactIDsInput, ContactIDsPage, "searchContactIDs"),
            (CreateContactFlow(connection), CreateContactInput, ContactMetadata, "createContact"),
            (UpdateContactFlow(connection), UpdateContactInput, ContactMetadata, "updateContact"),
            (DeleteContactFlow(connection), DeleteContactInput, DeletedContact, "deleteContact"),
            (ListContactNotesFlow(connection), ListContactNotesInput, ContactNotesPage, "listContactNotes"),
            (GetContactNoteFlow(connection), GetContactNoteInput, ContactNote, "getContactNote"),
            (CreateContactNoteFlow(connection), CreateContactNoteInput, ContactNote, "createContactNote"),
            (UpdateContactNoteFlow(connection), UpdateContactNoteInput, ContactNote, "updateContactNote"),
            (
                DeleteContactNoteFlow(connection),
                DeleteContactNoteInput,
                DeletedContactNote,
                "deleteContactNote",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as dex_client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, operation in flows:
                    case = cases[operation]
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"nimble-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, create_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
