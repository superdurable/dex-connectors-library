# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded pingpp provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.pingpp as provider

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/pingpp/scenarios.json")
CONNECTION = sdk.ConnectionRef("pingpp", "pingpp")


def make_client(client: object, recorder: conformance.ExchangeRecorder) -> provider.Client:
    """Build the provider client from synthetic Go scenario settings."""
    key = "" if recorder.scenario["name"].endswith("-credential-unavailable") else "sk_test_sampleSecret"
    return provider.Client(
        provider.Config(max_response_bytes=16 if recorder.scenario["name"].endswith("-oversize") else 262144),
        conformance.static_credentials(CONNECTION, provider.Credentials(sdk.SecretString(key))),
        client,
    )


ADAPTER = conformance.PythonOperationAdapter("pingpp", CONNECTION, provider, make_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare provider requests and SDK results with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke)
