# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded square provider exchanges."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.square as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

MISSING_CREDENTIAL_CASES = {
    "listPayments-defect",
    "listRefunds-defect",
    "listCustomers-defect",
    "listCatalogObjects-defect",
    "listLocations-defect",
}
SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/square/scenarios.json")
CONNECTION = sdk.ConnectionRef("square", "square")
ADAPTER = conformance.PythonOperationAdapter(
    "square",
    CONNECTION,
    connector,
    lambda http_client, recorder: connector.Client(
        connector.Config(base_url="http://127.0.0.1:12345"),
        conformance.static_credentials(
            CONNECTION,
            connector.Credentials(
                access_token=sdk.SecretString(
                    "" if recorder.scenario["name"] in MISSING_CREDENTIAL_CASES else "test-token"
                )
            ),
        ),
        http_client,
    ),
    with_context=True,
    decode_input_with_dex=True,
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare provider requests and SDK outcomes with Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
