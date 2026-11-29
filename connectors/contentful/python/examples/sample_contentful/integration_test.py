# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Contentful inspection Flow through a real Dex Worker and local HTTP provider."""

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

from dex_connectors.contentful import (
    Client,
    Config,
    ContentfulReadOutput,
    Credentials,
    new_connection,
)

from .delivery import DeliverySelection, InspectDeliveryFlow


async def test_inspects_resources_and_retries(tmp_path: Path) -> None:
    paths: list[str] = []
    responses = {
        "/spaces/space123": {"sys": {"id": "space123"}},
        "/spaces/space123/environments/master/assets?limit=2&skip=9007199254740993": {"items": []},
        "/spaces/space123/environments/master/assets/item": {
            "sys": {"id": "item"},
            "width": 9007199254740993,
        },
        "/spaces/space123/environments/master/content_types?limit=2": {"items": [{"sys": {"id": "item"}}]},
        "/spaces/space123/environments/master/content_types/item": {"sys": {"id": "item"}, "fields": []},
        "/spaces/space123/environments/master/locales": {"items": [{"code": "fr-CA"}]},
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
    reference = ConnectionRef("contentful", "contentful")
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    connection = new_connection(
        Client(Config(base_url=f"http://127.0.0.1:{server.server_port}"), credentials), reference
    )
    flow = InspectDeliveryFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=20)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            for request, path in (
                (DeliverySelection("space", "space123", "master", "item", 0, 0), "/spaces/space123"),
                (
                    DeliverySelection("assets", "space123", "master", "item", 2, 9007199254740993),
                    "/spaces/space123/environments/master/assets?limit=2&skip=9007199254740993",
                ),
                (
                    DeliverySelection("asset", "space123", "master", "item", 0, 0),
                    "/spaces/space123/environments/master/assets/item",
                ),
                (
                    DeliverySelection("contentTypes", "space123", "master", "item", 2, 0),
                    "/spaces/space123/environments/master/content_types?limit=2",
                ),
                (
                    DeliverySelection("contentType", "space123", "master", "item", 0, 0),
                    "/spaces/space123/environments/master/content_types/item",
                ),
                (
                    DeliverySelection("locales", "space123", "master", "item", 0, 0),
                    "/spaces/space123/environments/master/locales",
                ),
            ):
                flow_id = "contentful-schema-" + uuid4().hex
                await client.start_flow(flow, flow_id, request)
                result = await client.wait_for_flow(flow_id, timeout=timedelta(seconds=45))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ContentfulReadOutput).data == responses[path]
        assert paths == ["/spaces/space123", *responses]
    finally:
        await worker.stop()
        await task
        cache.close()
        await connection.aclose()
        server.shutdown()
        serving.join()
        server.server_close()
