# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded Polyv requests and decisions."""

import sys
from datetime import UTC, datetime
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.polyv as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/polyv/scenarios.json")
CONNECTION = sdk.ConnectionRef("polyv", "polyv")


def make_client(http_client: object, recorder: object) -> connector.Client:
    """Use Go recording's clock and synthetic credentials."""
    scenario = recorder.scenario  # type: ignore[attr-defined]
    defect = scenario["name"].endswith("defect")
    app_id = "app*~+&=/id" if scenario["name"].endswith("-encoded-account") else "testappid"
    secret = "987654321" if scenario["name"].endswith("-reflection") else "test-polyv-secret"
    return connector.Client(
        connector.Config(max_response_bytes=8 if scenario["name"].endswith("oversized") else 2097152),
        conformance.static_credentials(
            CONNECTION,
            connector.Credentials(
                "" if defect else app_id, sdk.SecretString("" if defect else secret)
            ),
        ),
        http_client,  # type: ignore[arg-type]
        clock=lambda: datetime.fromisoformat(scenario["fixedClock"]).astimezone(UTC),
    )


ADAPTER = conformance.PythonOperationAdapter("polyv", CONNECTION, connector, make_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare full requests, outputs and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke)
