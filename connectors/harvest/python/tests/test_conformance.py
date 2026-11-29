# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded harvest provider exchanges."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.harvest as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/harvest/scenarios.json")
    if scenario["operation"].startswith(("list", "get", "delete", "update", "stop"))
]
CONNECTION = sdk.ConnectionRef("harvest", "harvest")
ADAPTER = conformance.PythonOperationAdapter(
    "harvest",
    CONNECTION,
    connector,
    lambda http_client, recorder: connector.Client(
        connector.Config(
            account_id="123",
            base_url="http://127.0.0.1:12345",
            max_response_bytes=16 if recorder.scenario["name"].endswith("-byte-limit") else 0,
        ),
        conformance.static_credentials(
            CONNECTION,
            connector.Credentials(
                api_key=sdk.SecretString(
                    "" if recorder.scenario["name"].endswith("-invalid-token") else "test-secret-key"
                )
            ),
        ),
        http_client,
    ),
    with_context=True,
    input_types={
        "stopTimeEntry": connector.TimeEntryActionInput,
        "deleteTimeEntryExternalReference": connector.DeleteTimeEntryInput,
    },
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare provider requests and SDK outcomes with Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
