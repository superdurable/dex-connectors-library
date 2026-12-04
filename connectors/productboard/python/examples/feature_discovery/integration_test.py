# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Productboard Python Flow."""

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

from dex_connectors.productboard import (
    ArchivedNote,
    ArchiveNoteInput,
    Client,
    Config,
    CreateFeatureInput,
    CreateTextNoteInput,
    Credentials,
    DeletedFeature,
    DeletedNote,
    DeleteFeatureInput,
    DeleteNoteInput,
    FeatureMetadata,
    FeaturesPage,
    GetFeatureInput,
    GetNoteInput,
    ListFeaturesInput,
    ListNotesInput,
    NoteMetadata,
    NotesPage,
    RenamedNote,
    RenameFeatureInput,
    RenameNoteInput,
    new_connection,
)

from .flow import CONNECTION_NAME, FeatureDiscoveryFlow


@pytest.mark.asyncio
async def test_feature_discovery_retries_503(tmp_path: Path) -> None:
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
                "data": [{"id": "feature-1", "type": "feature", "fields": {"name": "Example feature"}}],
            },
        )

    reference = ConnectionRef("productboard", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-productboard-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v2"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = FeatureDiscoveryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"productboard-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListFeaturesInput(page_cursor=""))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(FeaturesPage).features[0].id == "feature-1"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_productboard_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a create retry."""
    from .operations import (
        ArchiveNoteFlow,
        CreateFeatureFlow,
        CreateTextNoteFlow,
        DeleteFeatureFlow,
        DeleteNoteFlow,
        GetFeatureFlow,
        GetNoteFlow,
        ListNotesFlow,
        RenameFeatureFlow,
        RenameNoteFlow,
    )

    fixture_path = Path(__file__).parents[5] / "conformance/connectors/productboard/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "getFeature": "getFeature-found",
        "createFeature": "createFeature-created",
        "renameFeature": "renameFeature-renamed",
        "deleteFeature": "deleteFeature-deleted",
        "listNotes": "listNotes-listed",
        "getNote": "getNote-found",
        "createTextNote": "createTextNote-created",
        "renameNote": "renameNote-renamed",
        "archiveNote": "archiveNote-archived",
        "deleteNote": "deleteNote-deleted",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {operation: case["exchanges"][0] for operation, case in cases.items()}
    received: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/v2")
        payload = json.loads(request.content) if request.content else None
        operation, exchange = next(
            (operation, candidate)
            for operation, candidate in replies.items()
            if (request.method, path, payload)
            == (candidate["method"], candidate["path"], candidate.get("requestBody"))
        )
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        received.append(operation)
        if operation == "createFeature" and received.count(operation) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("productboard", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(SecretString("sample-productboard-token"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/v2"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (GetFeatureFlow(connection), GetFeatureInput, FeatureMetadata, "getFeature"),
            (CreateFeatureFlow(connection), CreateFeatureInput, FeatureMetadata, "createFeature"),
            (RenameFeatureFlow(connection), RenameFeatureInput, FeatureMetadata, "renameFeature"),
            (DeleteFeatureFlow(connection), DeleteFeatureInput, DeletedFeature, "deleteFeature"),
            (ListNotesFlow(connection), ListNotesInput, NotesPage, "listNotes"),
            (GetNoteFlow(connection), GetNoteInput, NoteMetadata, "getNote"),
            (CreateTextNoteFlow(connection), CreateTextNoteInput, NoteMetadata, "createTextNote"),
            (RenameNoteFlow(connection), RenameNoteInput, RenamedNote, "renameNote"),
            (ArchiveNoteFlow(connection), ArchiveNoteInput, ArchivedNote, "archiveNote"),
            (DeleteNoteFlow(connection), DeleteNoteInput, DeletedNote, "deleteNote"),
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
                    flow_id = f"productboard-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, "createFeature"])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
