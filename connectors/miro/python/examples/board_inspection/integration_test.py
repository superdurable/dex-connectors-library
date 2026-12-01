# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Miro's examples against a local Dex Worker and an HTTP fixture."""

import asyncio
import json
import os
from collections.abc import Callable
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Any, cast
from urllib.parse import urlencode
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.miro import (
    BoardItemMetadata,
    BoardItemsPage,
    BoardMembersPage,
    BoardMetadata,
    BoardsPage,
    Client,
    Config,
    Connection,
    Credentials,
    new_connection,
)

from .flow import CONNECTION_NAME, BoardInspectionFlow, BoardInspectionRequest
from .get_board_item import GetBoardItemFlow, GetBoardItemRequest
from .list_board_items import ListBoardItemsFlow, ListBoardItemsRequest
from .list_board_members import ListBoardMembersFlow, ListBoardMembersRequest
from .list_boards import ListBoardsFlow, ListBoardsRequest

_FIXTURE = Path(__file__).resolve().parents[5] / "conformance/connectors/miro/scenarios.json"


class MiroFixture(ThreadingHTTPServer):
    def __init__(self, exchange: dict[str, Any]) -> None:
        super().__init__(("127.0.0.1", 0), MiroHandler)
        query = urlencode(sorted(exchange.get("query", {}).items()), doseq=True)
        self.expected_path = "/v2" + exchange["path"] + ("?" + query if query else "")
        self.expected_auth = exchange["requestHeaders"]["Authorization"][0]
        self.requests: list[str] = []
        self.body = exchange["body"].encode("utf-8")
        self.thread = Thread(target=self.serve_forever, daemon=True)

    def __enter__(self) -> "MiroFixture":
        self.thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self.shutdown()
        self.thread.join()
        self.server_close()


class MiroHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        fixture = cast(MiroFixture, self.server)
        fixture.requests.append(self.path)
        if self.path != fixture.expected_path:
            self.send_error(404)
        elif self.headers.get("Authorization") != fixture.expected_auth:
            self.send_error(401)
        elif self.headers.get("Accept") != "application/json":
            self.send_error(400)
        else:
            status = 503 if len(fixture.requests) == 1 else 200
            body = b"" if status == 503 else fixture.body
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)


@pytest.mark.parametrize(
    ("scenario_name", "flow_type", "input_type", "output_type"),
    [
        ("getBoard-found", BoardInspectionFlow, BoardInspectionRequest, BoardMetadata),
        ("listBoards-listed", ListBoardsFlow, ListBoardsRequest, BoardsPage),
        ("listBoardItems-listed", ListBoardItemsFlow, ListBoardItemsRequest, BoardItemsPage),
        ("getBoardItem-found", GetBoardItemFlow, GetBoardItemRequest, BoardItemMetadata),
        ("listBoardMembers-listed", ListBoardMembersFlow, ListBoardMembersRequest, BoardMembersPage),
    ],
)
async def test_miro_flow_retries_503(
    tmp_path: Path,
    scenario_name: str,
    flow_type: Callable[[Connection], dex.Flow[Any]],
    input_type: type[Any],
    output_type: type[Any],
) -> None:
    """Verify the checked-in Flow retries once and returns the exact Go projection."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    scenarios = json.loads(_FIXTURE.read_text())["scenarios"]
    scenario = next(row for row in scenarios if row["name"] == scenario_name)
    reference = ConnectionRef("miro", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-miro-access-token"))
    with MiroFixture(scenario["exchanges"][0]) as fixture:
        async with httpx.AsyncClient() as http_client:
            provider = Client(
                Config(base_url=f"http://127.0.0.1:{fixture.server_port}/v2"),
                StaticCredentialProvider({reference: credentials}),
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
                async with dex.AsyncClient(
                    registry, cache, dex.ClientOptions(server_address=address)
                ) as client:
                    flow_id = f"miro-python-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, input_type(**scenario["input"]))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = dex.CodecRegistry().resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == scenario["expected"]["output"]
                    assert fixture.requests == [fixture.expected_path] * 2
            finally:
                await worker.stop()
                await worker_task
                cache.close()
                await connection.aclose()
