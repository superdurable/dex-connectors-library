# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded Close provider scenarios through the Python package."""

import json
import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.close as close

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

DECLARED = {
    factory["operationId"]
    for factory in json.loads((Path(close.__file__).parent / "dex-connector.json").read_text())["factories"]
}
SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/close/scenarios.json")
    if scenario["operation"] in DECLARED
]
assert {scenario["operation"] for scenario in SCENARIOS} == DECLARED
CONNECTION = sdk.ConnectionRef("close", "close")
ADAPTER = conformance.PythonOperationAdapter(
    "close",
    CONNECTION,
    close,
    lambda client, recorder: close.Client(
        close.Config(
            base_url="http://127.0.0.1:21244/api/v1",
            max_response_bytes=16 if recorder.scenario["name"] == "getLead-oversize" else 4194304,
        ),
        conformance.static_credentials(
            CONNECTION,
            close.Credentials(
                sdk.SecretString(
                    "" if recorder.scenario["name"] == "getLead-missing-key" else "test-secret-key"
                )
            ),
        ),
        client,
    ),
    with_context=True,
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Check provider requests and operation outcomes against Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
