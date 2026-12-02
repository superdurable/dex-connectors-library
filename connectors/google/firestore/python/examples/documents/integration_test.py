# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Firestore Python Flow."""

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

from dex_connectors.google_firestore import (
    Client,
    CollectionsPage,
    Config,
    Credentials,
    DocumentDetailsPage,
    DocumentsPage,
    FirestoreDocument,
    GetDocumentInput,
    ListDocumentsInput,
    ListRootCollectionsInput,
    QueriedDocuments,
    RunDocumentQueryInput,
    WriteDocumentInput,
    new_connection,
)

from .flow import CONNECTION_NAME, DocumentsFlow
from .operations import (
    CreateDocumentFlow,
    DeleteDocumentFlow,
    GetDocumentFlow,
    ListDocumentDetailsFlow,
    ListRootCollectionsFlow,
    PutDocumentFlow,
    RunDocumentQueryFlow,
)


@pytest.mark.asyncio
async def test_documents_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-google-firestore-token"
        assert request.url.path == "/v1/projects/sample-project/databases/(default)/documents/events"
        assert request.url.params["pageSize"] == "100"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "documents": [
                    {"name": "projects/sample-project/databases/(default)/documents/events/sample_document"}
                ],
                "nextPageToken": None,
            },
        )

    reference = ConnectionRef("google-firestore", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-google-firestore-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = DocumentsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google_firestore-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, ListDocumentsInput(project_id="sample-project", collection_id="events")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                expected_name = "projects/sample-project/databases/(default)/documents/events/sample_document"
                assert result.single_output(DocumentsPage).documents[0].name == expected_name
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_firestore_read_flows(tmp_path: Path) -> None:
    """Run every new resource Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/google/firestore/scenarios.json"
    cases = {
        "Firestore" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == case["operation"] + "-success"
    }
    replies = {
        (case["exchanges"][0]["method"], case["exchanges"][0]["path"]): case["exchanges"][0]
        for case in cases.values()
    }
    create_path = cases["FirestoreCreateDocumentPython"]["exchanges"][0]["path"]
    create_name = cases["FirestoreCreateDocumentPython"]["expected"]["output"]["name"]
    create_sends = create_reads = 0
    stored: dict[str, object] | None = None

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal create_sends, create_reads, stored
        assert request.headers["Authorization"] == "Bearer synthetic-firestore-token"
        if request.method == "GET" and request.url.path == "/v1/" + create_name and stored is not None:
            create_reads += 1
            return httpx.Response(200, json=stored)
        exchange = replies[(request.method, request.url.path)]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        if request.method in ("POST", "PATCH"):
            assert request.headers["Content-Type"] == "application/json"
            submitted = json.loads(request.content)
            if request.method == "POST" and request.url.path == create_path:
                create_sends += 1
                fields = submitted["fields"]
                expected = dict(exchange["requestBody"]["fields"])
                expected.pop("dexRequestId")
                assert {key: value for key, value in fields.items() if key != "dexRequestId"} == expected
                marker = fields["dexRequestId"]["stringValue"]
                assert len(marker) == 32 and all(char in "0123456789abcdef" for char in marker)
                stored = {"name": create_name, "fields": fields}
                return httpx.Response(500)
            assert submitted == exchange["requestBody"]
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("google-firestore", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-firestore-token"),
        SecretString("synthetic-refresh"),
    )
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (GetDocumentFlow(connection), GetDocumentInput, FirestoreDocument),
            (ListDocumentDetailsFlow(connection), ListDocumentsInput, DocumentDetailsPage),
            (CreateDocumentFlow(connection), WriteDocumentInput, FirestoreDocument),
            (PutDocumentFlow(connection), WriteDocumentInput, FirestoreDocument),
            (DeleteDocumentFlow(connection), GetDocumentInput, FirestoreDocument),
            (RunDocumentQueryFlow(connection), RunDocumentQueryInput, QueriedDocuments),
            (ListRootCollectionsFlow(connection), ListRootCollectionsInput, CollectionsPage),
        ]
        registry = dex.Registry([flow for flow, _, _ in flows], allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, input_type, output_type in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"google-firestore-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert create_sends == create_reads == 1
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
