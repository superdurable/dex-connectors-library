# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Deel provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.deel as deel

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/deel/scenarios.json")
CONNECTION = sdk.ConnectionRef("deel", "deel")


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    token = "" if scenario["name"] == "getContract-missingToken" else "sample-deel-api-token"
    limit = 16 if scenario["name"] == "listContracts-oversized" else 1 << 20
    adapter = conformance.PythonOperationAdapter(
        "deel",
        CONNECTION,
        deel,
        lambda http_client, _recorder: deel.Client(
            deel.Config(base_url="http://127.0.0.1:8848/api", max_response_bytes=limit),
            conformance.static_credentials(CONNECTION, deel.Credentials(sdk.SecretString(token))),
            http_client,
        ),
    )
    await conformance.replay(scenario, adapter.invoke, path_prefix="/api")
