# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-verified Alpha Vantage requests through the Python package."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.alphavantage as alphavantage

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/alphavantage/scenarios.json")
CONNECTION = sdk.ConnectionRef("alphavantage", "alphavantage")
ADAPTER = conformance.PythonOperationAdapter(
    "alphavantage",
    CONNECTION,
    alphavantage,
    lambda http_client, recorder: alphavantage.Client(
        alphavantage.Config(
            base_url="http://127.0.0.1:21101",
            max_response_bytes=12 if recorder.scenario["name"].endswith("-over-limit") else 1048576,
        ),
        sdk.StaticCredentialProvider(
            {}
            if recorder.scenario["name"].endswith("-missing-key")
            else {CONNECTION: alphavantage.Credentials(sdk.SecretString("test-key-123"))}
        ),
        http_client,
    ),
    input_types={
        "getGlobalQuote": alphavantage.StockInput,
        "getTimeSeriesDaily": alphavantage.StockInput,
        "searchSymbols": alphavantage.SymbolSearchInput,
        "getCurrencyExchangeRate": alphavantage.CurrencyPairInput,
        "getMarketStatus": alphavantage.MarketStatusInput,
        "getTopGainersLosers": alphavantage.MarketMoversInput,
    },
    decode_input_with_dex=True,
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Match provider requests, outputs, and retry decisions against Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
