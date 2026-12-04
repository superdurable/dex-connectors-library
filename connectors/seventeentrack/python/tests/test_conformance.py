# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded SeventeenTrack shipment-list scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.seventeentrack as seventeentrack

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/seventeentrack/scenarios.json")
CONNECTION = sdk.ConnectionRef("seventeentrack", "seventeentrack")
ADAPTER = conformance.PythonOperationAdapter(
    "seventeentrack",
    CONNECTION,
    seventeentrack,
    lambda http_client, recorder: seventeentrack.Client(
        seventeentrack.Config(
            max_response_bytes=16 if recorder.scenario["name"].endswith("-smallLimit") else 1048576
        ),
        conformance.static_credentials(
            CONNECTION,
            seventeentrack.Credentials(
                sdk.SecretString(
                    "invalid key" if recorder.scenario["name"].endswith("-invalidKey") else "secretTestKey"
                )
            ),
        ),
        http_client,
    ),
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare shipment-list requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke)
