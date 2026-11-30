# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded public HTTP scenarios for all five Queries."""

import sys
from datetime import datetime
from pathlib import Path

import httpx
import pytest
from dex_connectors.sdk import ConnectionRef

import dex_connectors.superdurable_web_feed as provider

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/superdurable/web-feed/scenarios.json")


def create_client(http_client: object, recorder: conformance.ExchangeRecorder) -> provider.Client:
    assert isinstance(http_client, httpx.AsyncClient)
    instant = datetime.fromisoformat(recorder.scenario["fixedClock"])
    return provider.Client(provider.Config(), http_client, clock=lambda: instant)


ADAPTER = conformance.PythonOperationAdapter(
    "web-feed",
    ConnectionRef("web-feed", "web-feed-public"),
    provider,
    create_client,
    decode_input_with_dex=True,
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_go_recording(scenario: dict[str, object]) -> None:
    await conformance.replay(scenario, ADAPTER.invoke)
