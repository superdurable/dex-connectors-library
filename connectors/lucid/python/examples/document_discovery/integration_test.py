# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Lucid Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.lucid import (
    Client,
    Config,
    Credentials,
    DocumentDetails,
    DocumentsPage,
    ListDocumentsInput,
    new_connection,
)

from .flow import CONNECTION_NAME, DocumentDiscoveryFlow
from .search_details import DocumentMatch, SearchDocumentDetailsFlow, SearchRequest


@pytest.mark.asyncio
async def test_document_discovery_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200, json=[{"documentId": "110808fd-4553-4316-bccf-4f25ff59a532", "title": "Example document"}]
        )

    reference = ConnectionRef("lucid", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-lucid-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = DocumentDiscoveryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"lucid-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListDocumentsInput(page_token=""))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert (
                    result.single_output(DocumentsPage).documents[0].id
                    == "110808fd-4553-4316-bccf-4f25ff59a532"
                )
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_search_and_lookup_retry_and_empty_results(tmp_path: Path) -> None:
    """Retry only the metadata lookup, and finish an empty page without issuing a lookup."""
    document_id = "110808fd-4553-4316-bccf-4f25ff59a532"
    requests: list[str] = []

    class Provider(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            pass

        def reply(self, status: int, body: object) -> None:
            payload = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def authorized(self) -> bool:
            return (
                self.headers.get("Authorization") == "Bearer sample-lucid-key"
                and self.headers.get("Lucid-Api-Version") == "1"
            )

        def do_POST(self) -> None:
            requests.append("search")
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if (
                not self.authorized()
                or self.path != "/v1/documents/search?pageSize=200"
                or body.get("excludeTrashed") is not True
            ):
                self.reply(400, {})
                return
            self.reply(
                200,
                [{"documentId": document_id, "title": "Project map"}]
                if body["keywords"] == "roadmap"
                else [],
            )

        def do_GET(self) -> None:
            requests.append("get")
            if not self.authorized() or self.path != "/v1/documents/" + document_id:
                self.reply(400, {})
                return
            if requests.count("get") == 1:
                self.reply(503, {})
                return
            self.reply(
                200,
                {
                    "documentId": document_id,
                    "title": "Project map",
                    "product": "lucidchart",
                    "version": 4,
                    "pageCount": 2,
                    "canEdit": True,
                    "owner": {"email": "unused@example.invalid"},
                },
            )

    provider = ThreadingHTTPServer(("127.0.0.1", 0), Provider)
    thread = Thread(target=provider.serve_forever, daemon=True)
    thread.start()
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("lucid", CONNECTION_NAME)
    connection = new_connection(
        Client(
            Config(base_url=f"http://127.0.0.1:{provider.server_port}/v1"),
            StaticCredentialProvider({reference: Credentials(SecretString("sample-lucid-key"))}),
        ),
        reference,
    )
    flow = SearchDocumentDetailsFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "search-blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            for keywords, expected in [
                (
                    " roadmap ",
                    DocumentMatch(DocumentDetails(document_id, "Project map", "lucidchart", 4, 2, True)),
                ),
                ("absent", DocumentMatch()),
            ]:
                flow_id = f"lucid-search-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, SearchRequest(keywords=keywords))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(DocumentMatch) == expected
        assert requests == ["search", "get", "get", "search"]
    finally:
        await worker.stop()
        await task
        cache.close()
        await connection.aclose()
        provider.shutdown()
        provider.server_close()
        thread.join()
