# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded Brevo exchanges through the published Python operations."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.brevo as brevo

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/brevo/scenarios.json")
CONNECTION = sdk.ConnectionRef("brevo", "brevo")
ADAPTER = conformance.PythonOperationAdapter(
    "brevo",
    CONNECTION,
    brevo,
    lambda client, recorder: brevo.Client(
        brevo.Config(base_url="http://127.0.0.1:8848/v3"),
        conformance.static_credentials(
            CONNECTION,
            brevo.Credentials(
                sdk.SecretString(
                    "" if recorder.scenario["name"].endswith("-missing-credentials") else "brevo-test-key"
                )
            ),
        ),
        client,
    ),
    with_context=True,
    decode_input_with_dex=True,
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Check provider requests and operation outcomes against Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
