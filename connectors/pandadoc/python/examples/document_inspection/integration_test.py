# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the PandaDoc Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import TypeVar
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.pandadoc import (
    Client,
    Config,
    CreateDocumentInput,
    Credentials,
    DeleteDocumentInput,
    DocumentAction,
    DocumentPage,
    DocumentRecipient,
    DocumentStatus,
    GetDocumentInput,
    ListDocumentsInput,
    SendDocumentInput,
    UpdateDocumentInput,
    new_connection,
)

from .documents import (
    CreateDocumentFlow,
    DeleteDocumentFlow,
    ListDocumentsFlow,
    SendDocumentFlow,
    UpdateDocumentFlow,
)
from .flow import CONNECTION_NAME, DocumentInspectionFlow


@pytest.mark.asyncio
async def test_document_inspection_retries_503(tmp_path: Path) -> None:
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
                "id": "fANp5wW5EwY7AkiTkTGekZ",
                "name": "Example agreement",
                "status": "document.completed",
            },
        )

    reference = ConnectionRef("pandadoc", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-pandadoc-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/public/v1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = DocumentInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"pandadoc-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetDocumentInput(document_id="fANp5wW5EwY7AkiTkTGekZ"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(DocumentStatus).id == "fANp5wW5EwY7AkiTkTGekZ"
                assert result.single_output(DocumentStatus).status == "document.completed"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_document_write_and_read_back_flows(tmp_path: Path) -> None:
    """Confirm creation by its call marker and verify each document Flow through Dex."""
    document_id = "synthetic-document"
    template_id = "synthetic-template"
    marker = ""
    name = "Draft"
    calls: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal marker, name
        assert request.headers["authorization"] == "API-Key sample-pandadoc-api-key"
        path = request.url.path
        if path == "/public/v1/documents" and request.method == "POST":
            assert not marker
            payload = json.loads(request.content)
            marker = payload["metadata"]["dex_call_id"]
            assert marker
            assert payload["name"] == name and payload["template_uuid"] == template_id
            assert payload["recipients"] == [{"email": "signer@example.invalid", "role": "Signer"}]
            calls.append("create")
            return httpx.Response(500)
        if path == "/public/v1/documents":
            assert request.method == "GET"
            if request.url.params.get("metadata_dex_call_id"):
                assert (
                    request.url.params["metadata_dex_call_id"] == marker
                    and request.url.params["count"] == "2"
                )
                calls.append("confirm")
            else:
                assert request.url.params["q"] == "Draft" and request.url.params["count"] == "10"
                calls.append("list")
            return httpx.Response(
                200,
                json={
                    "count": 1,
                    "results": [
                        {"id": document_id, "name": name, "status": "document.draft"},
                    ],
                },
            )
        if path == f"/public/v1/documents/{document_id}/send":
            assert request.method == "POST"
            assert json.loads(request.content) == {"subject": "Review", "message": "", "silent": True}
            calls.append("send")
            return httpx.Response(500 if calls.count("send") == 1 else 204)
        assert path == f"/public/v1/documents/{document_id}"
        if request.method == "PATCH":
            assert json.loads(request.content) == {"name": "Renamed"}
            name = "Renamed"
            calls.append("update")
            return httpx.Response(204)
        assert request.method == "DELETE"
        calls.append("delete")
        return httpx.Response(404, json={"error": {"message": "Document not found"}})

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("pandadoc", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("sample-pandadoc-api-key"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/public/v1"), credentials, http_client)
        connection = new_connection(provider, reference)
        create = CreateDocumentFlow(connection)
        search = ListDocumentsFlow(connection)
        update = UpdateDocumentFlow(connection)
        send = SendDocumentFlow(connection)
        remove = DeleteDocumentFlow(connection)
        registry = dex.Registry([create, search, update, send, remove], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                source = CreateDocumentInput(
                    template_id, name, (DocumentRecipient("signer@example.invalid", "Signer"),)
                )
                created = await _run_document_flow(client, create, source, DocumentStatus)
                listed = await _run_document_flow(
                    client, search, ListDocumentsInput("Draft", 10, 1), DocumentPage
                )
                updated = await _run_document_flow(
                    client, update, UpdateDocumentInput(created.id, "Renamed"), DocumentAction
                )
                sent = await _run_document_flow(
                    client, send, SendDocumentInput(created.id, "Review", silent=True), DocumentAction
                )
                deleted = await _run_document_flow(
                    client, remove, DeleteDocumentInput(created.id), DocumentAction
                )
                assert created.id == document_id and listed.results == (created,)
                assert updated.document_id == sent.document_id == deleted.document_id == document_id
                assert calls == ["create", "confirm", "list", "update", "send", "send", "delete"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


async def _run_document_flow(
    client: dex.AsyncClient, flow: dex.Flow[_Input], value: _Input, output_type: type[_Output]
) -> _Output:
    flow_id = f"pandadoc-python-documents-{uuid4().hex}"
    await client.start_flow(flow, flow_id, value)
    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=35)), 40)
    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
    return result.single_output(output_type)
