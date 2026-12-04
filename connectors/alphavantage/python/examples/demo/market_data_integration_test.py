# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify the published API through a real Dex Worker and a loopback Alpha Vantage server."""

import asyncio
import json
import os
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Any
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import dex
import pytest
from dex_connectors.sdk import Call, ConnectionRef, SecretString

import dex_connectors.alphavantage as av

from .get_currency_exchange_rate import GetCurrencyExchangeRateFlow, GetCurrencyExchangeRateRequest
from .get_market_status import GetMarketStatusFlow, GetMarketStatusRequest
from .get_time_series_daily import GetTimeSeriesDailyFlow, GetTimeSeriesDailyRequest
from .get_top_gainers_losers import GetTopGainersLosersFlow, GetTopGainersLosersRequest
from .search_symbols import SearchSymbolsFlow, SearchSymbolsRequest


class MarketFeed:
    """Answer the recorded query after one HTTP 200 rate-limit notice and rotate the test key."""

    def __init__(self, exchange: dict[str, Any]):
        self.exchange = exchange
        self.requests = 0

    async def resolve(self, call: Call) -> av.Credentials:
        return av.Credentials(SecretString(self.key()))

    def key(self) -> str:
        return "test-key-123" if self.requests == 0 else "updated-test-key"

    def answer(self, path: str, accept: str | None) -> tuple[int, bytes]:
        url = urlsplit(path)
        expected = {**self.exchange["query"], "apikey": [self.key()]}
        if (
            url.path != self.exchange["path"]
            or parse_qs(url.query) != expected
            or accept != "application/json"
        ):
            return 403, b"{}"
        self.requests += 1
        if self.requests == 1:
            return 200, b'{"Note":"rate limit"}'
        return self.exchange["status"], self.exchange["body"].encode()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("operation", "flow_type", "request_type", "output_type"),
    [
        ("searchSymbols", SearchSymbolsFlow, SearchSymbolsRequest, av.SymbolSearchOutput),
        ("getTimeSeriesDaily", GetTimeSeriesDailyFlow, GetTimeSeriesDailyRequest, av.DailySeriesOutput),
        (
            "getCurrencyExchangeRate",
            GetCurrencyExchangeRateFlow,
            GetCurrencyExchangeRateRequest,
            av.CurrencyExchangeRateOutput,
        ),
        ("getMarketStatus", GetMarketStatusFlow, GetMarketStatusRequest, av.MarketStatusOutput),
        ("getTopGainersLosers", GetTopGainersLosersFlow, GetTopGainersLosersRequest, av.MarketMoversOutput),
    ],
)
async def test_market_query_retry(
    tmp_path: Path, operation: str, flow_type: Any, request_type: Any, output_type: Any
) -> None:
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/alphavantage/scenarios.json",
        )
    )
    scenarios = json.loads(fixture.read_bytes())["scenarios"]
    scenario = next(item for item in scenarios if item["name"] == operation + "-found")
    feed = MarketFeed(scenario["exchanges"][0])

    class Provider(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            status, body = feed.answer(self.path, self.headers.get("Accept"))
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            # Alpha Vantage request URLs contain credential material.
            return

    with ThreadingHTTPServer(("127.0.0.1", 0), Provider) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        reference = ConnectionRef("alphavantage", "alphavantage")
        provider = av.Client(av.Config(base_url=f"http://127.0.0.1:{server.server_port}"), feed)
        connection = av.new_connection(provider, reference)
        flow = flow_type(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        codecs = dex.CodecRegistry()
        task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"av-market-{uuid4().hex}"
                request = codecs.resolve(request_type).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(scenario["input"]))
                )
                await client.start_flow(flow, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                assert json.loads(encoded.data) == scenario["expected"]["output"]
                assert feed.requests == 2
        finally:
            await worker.stop()
            await task
            cache.close()
            await connection.aclose()
            server.shutdown()
            thread.join()
