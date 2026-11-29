# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay exact Go-recorded BaishanCloud provider requests and decisions."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.baishancloud as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/baishancloud/scenarios.json")
CONNECTION = sdk.ConnectionRef("baishancloud", "baishancloud")


def replay_client(http_client, recorder):
    """Use the same private test credentials and byte limit as Go record mode."""
    name = recorder.scenario["name"]
    token = {
        "describeDomain-bad-token": "bad token",
        "describeDomain-reserved-token": "x+&%/#",
    }.get(name, "secretToken")
    return connector.Client(
        connector.Config(
            base_url="http://127.0.0.1:8848",
            max_response_bytes=16 if name.endswith("-oversized") else 1048576,
        ),
        conformance.static_credentials(CONNECTION, connector.Credentials(sdk.SecretString(token))),
        http_client,
    )


ADAPTER = conformance.PythonOperationAdapter("baishancloud", CONNECTION, connector, replay_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare complete requests and SDK-encoded outcomes with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke)
