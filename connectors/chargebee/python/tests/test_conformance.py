# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Chargebee provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.chargebee as chargebee

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/chargebee/scenarios.json")
CONNECTION = sdk.ConnectionRef("chargebee", "chargebee")
TEST_CREDENTIALS = chargebee.Credentials(sdk.SecretString("sample-chargebee-api-token"))
ADAPTER = conformance.PythonOperationAdapter(
    "chargebee",
    CONNECTION,
    chargebee,
    lambda http_client, recorder: chargebee.Client(
        chargebee.Config(
            base_url="http://127.0.0.1:8848/api",
            max_response_bytes=16 if recorder.scenario["name"].endswith("-smallLimit") else 1048576,
        ),
        conformance.static_credentials(CONNECTION, TEST_CREDENTIALS),
        http_client,
    ),
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="/api")
