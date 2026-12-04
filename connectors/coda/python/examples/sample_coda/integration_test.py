# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the schema discovery Flow through a real Dex Worker and local HTTP provider."""

import asyncio
import json
import os
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from uuid import uuid4

import dex
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.coda import (
    Client,
    Column,
    ColumnsPage,
    Config,
    Credentials,
    ListDocsInput,
    new_connection,
)

from .table_schema import TableSchemaFlow


async def test_discovers_columns_and_handles_empty_pages(tmp_path: Path) -> None:
    paths: list[str] = []
    docs = "/apis/v1/docs"
    doc = docs + "/doc-1"
    table = doc + "/tables/grid-1"
    responses = {
        docs + "?limit=1": {"items": [{"id": "doc-1", "name": "Workspace"}]},
        doc: {"id": "doc-1", "name": "Workspace"},
        doc + "/tables?limit=1": {"items": [{"id": "grid-1", "name": "Tasks"}]},
        table: {"id": "grid-1", "name": "Tasks"},
        table + "/columns": {"items": [{"id": "c-1", "name": "Due"}], "nextPageToken": "more"},
        docs + "?pageToken=empty": {"items": []},
        docs + "?pageToken=no-tables": {"items": [{"id": "empty-doc", "name": "Empty"}]},
        docs + "/empty-doc": {"id": "empty-doc", "name": "Empty"},
        docs + "/empty-doc/tables?limit=1": {"items": []},
    }

    class Provider(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            paths.append(self.path)
            if self.headers.get("Authorization") != "Bearer test-token":
                self.send_error(401)
                return
            if self.path not in responses:
                self.send_error(404)
                return
            if len(paths) == 1:
                self.send_error(503)
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(responses[self.path]).encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Provider)
    serving = Thread(target=server.serve_forever)
    serving.start()
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("coda", "coda")
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    connection = new_connection(
        Client(Config(base_url=f"http://127.0.0.1:{server.server_port}/apis/v1"), credentials), reference
    )
    flow = TableSchemaFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=20)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            for page, expected in (
                (ListDocsInput(limit=1), ColumnsPage((Column("c-1", "Due"),), "more")),
                (ListDocsInput(page_token="empty"), ColumnsPage()),
                (ListDocsInput(page_token="no-tables"), ColumnsPage()),
            ):
                flow_id = "coda-schema-" + uuid4().hex
                await client.start_flow(flow, flow_id, page)
                result = await client.wait_for_flow(flow_id, timeout=timedelta(seconds=45))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ColumnsPage) == expected
        assert paths == [docs + "?limit=1", *responses]
    finally:
        await worker.stop()
        await task
        cache.close()
        await connection.aclose()
        server.shutdown()
        serving.join()
        server.server_close()
