# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Pinterest Python Flow."""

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

import dex_connectors.pinterest as pinterest
from dex_connectors.pinterest import (
    Client,
    Config,
    Credentials,
    ListPinsInput,
    PinsPage,
    new_connection,
)

from .flow import CONNECTION_NAME, PinsFlow
from .get_board import GetBoardFlow, GetBoardRequest
from .get_pin import GetPinFlow, GetPinRequest
from .list_board_pins import ListBoardPinsFlow, ListBoardPinsRequest
from .list_board_section_pins import ListBoardSectionPinsFlow, ListBoardSectionPinsRequest
from .list_board_sections import ListBoardSectionsFlow, ListBoardSectionsRequest
from .list_boards import ListBoardsFlow, ListBoardsRequest


@pytest.mark.asyncio
async def test_pins_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-pinterest-token"
        assert request.url.path == "/v5/pins"
        assert request.url.params["page_size"] == "25"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "items": [{"id": "123456789", "board_id": "987654321", "title": "Example Pin"}],
                "bookmark": None,
            },
        )

    reference = ConnectionRef("pinterest", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-pinterest-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = PinsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"pinterest-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListPinsInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(PinsPage).pins[0].id == "123456789"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.parametrize(
    ("flow_type", "input_value", "expected_output", "scenario_name"),
    [
        (
            GetBoardFlow,
            GetBoardRequest(board_id="987654321"),
            pinterest.Board(id="987654321", name="Example Board"),
            "getBoard-found",
        ),
        (
            GetPinFlow,
            GetPinRequest(pin_id="123456789"),
            pinterest.Pin(board_id="987654321", id="123456789", title="Example Pin"),
            "getPin-found",
        ),
        (
            ListBoardsFlow,
            ListBoardsRequest(bookmark="next-page", page_size=2),
            pinterest.BoardsPage(
                boards=(pinterest.Board(id="987654321", name="Example Board"),),
                next_bookmark="following-page",
            ),
            "listBoards-listed",
        ),
        (
            ListBoardPinsFlow,
            ListBoardPinsRequest(board_id="987654321", bookmark="next-page", page_size=2),
            pinterest.PinsPage(
                next_bookmark="",
                pins=(pinterest.Pin(board_id="987654321", id="123456789", title="Example Pin"),),
            ),
            "listBoardPins-listed",
        ),
        (
            ListBoardSectionsFlow,
            ListBoardSectionsRequest(board_id="987654321", bookmark="next-page", page_size=2),
            pinterest.BoardSectionsPage(
                next_bookmark="", sections=(pinterest.BoardSection(id="112233445", name="Saved Ideas"),)
            ),
            "listBoardSections-listed",
        ),
        (
            ListBoardSectionPinsFlow,
            ListBoardSectionPinsRequest(
                board_id="987654321", bookmark="next-page", page_size=2, section_id="112233445"
            ),
            pinterest.PinsPage(
                next_bookmark="",
                pins=(pinterest.Pin(board_id="987654321", id="123456789", title="Example Pin"),),
            ),
            "listBoardSectionPins-listed",
        ),
    ],
)
async def test_board_query_flow(tmp_path, flow_type, input_value, expected_output, scenario_name):
    """Run the public Step against the Go-recorded HTTP exchange in a real Worker."""
    fixtures = json.loads(
        (Path(__file__).resolve().parents[5] / "conformance/connectors/pinterest/scenarios.json").read_text()
    )
    exchange = next(s for s in fixtures["scenarios"] if s["name"] == scenario_name)["exchanges"][0]
    requests = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert dict(request.url.params) == {
            key: values[0] for key, values in exchange.get("query", {}).items()
        }
        for key, values in exchange["requestHeaders"].items():
            assert request.headers[key] == values[0]
        requests.append(request)
        return httpx.Response(exchange["status"], content=exchange["body"])

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("pinterest", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("test-pinterest-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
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
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"pinterest-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, input_value)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(type(expected_output)) == expected_output
                assert len(requests) == 1
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
