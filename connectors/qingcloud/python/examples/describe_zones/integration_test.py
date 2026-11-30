# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify Qingcloud Query retry and persistence across a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import dex
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.qingcloud import (
    Client,
    Config,
    Credentials,
    DescribeZonesInput,
    ZonesPage,
    new_connection,
)

from .flow import CONNECTION_NAME, QingcloudDescribeZonesFlow


@pytest.mark.asyncio
async def test_query_retries_503_and_persists_result(tmp_path: Path) -> None:
    """Commit the typed output after an availability retry."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[str] = []

    class ZonesHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            requests.append(self.path)
            response = (
                b'{"action":"DescribeZonesResponse","ret_code":0,"total_count":9223372036854775807,'
                b'"zone_set":[{"zone_id":"pek3a","status":"active"}]}'
            )
            self.send_response(503 if len(requests) == 1 else 200)
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)

        def log_message(self, format: str, *args: object) -> None:
            pass  # Signed query strings must stay out of HTTP access logs.

    reference = ConnectionRef("qingcloud", CONNECTION_NAME)
    credentials = Credentials("test-key", SecretString("test-secret"))
    with ThreadingHTTPServer(("127.0.0.1", 0), ZonesHandler) as service:
        serving = Thread(target=service.serve_forever, daemon=True)
        serving.start()
        config = Config(base_url=f"http://127.0.0.1:{service.server_port}")
        provider = Client(config, StaticCredentialProvider({reference: credentials}))
        connection = new_connection(provider, reference)
        flow = QingcloudDescribeZonesFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                flow_id = f"qingcloud-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, DescribeZonesInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ZonesPage).total_count == 2**63 - 1
                assert len(requests) == 2
                for path in requests:
                    target = urlsplit(path)
                    assert target.path == "/iaas/"
                    query = parse_qs(target.query)
                    assert query["action"] == ["DescribeZones"]
                    assert query["access_key_id"] == ["test-key"]
                    assert query["signature"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            service.shutdown()
            serving.join()
