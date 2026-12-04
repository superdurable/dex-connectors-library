# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded Showapi provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.showapi as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/showapi/scenarios.json")
CONNECTION = sdk.ConnectionRef("showapi", "showapi")


def make_client(client: object, recorder: conformance.ExchangeRecorder) -> connector.Client:
    """Build the Query using synthetic recorded credentials."""
    config = connector.Config(
        max_response_bytes=8 if recorder.scenario["name"].endswith("-oversized") else 1 << 20
    )
    key = "" if recorder.scenario["name"].endswith("-invalid-key") else "secretKey"
    credentials = connector.Credentials(sdk.SecretString(key))
    return connector.Client(config, conformance.static_credentials(CONNECTION, credentials), client)


ADAPTER = conformance.PythonOperationAdapter("showapi", CONNECTION, connector, make_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare provider requests and decisions with Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
