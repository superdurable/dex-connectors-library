# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay exact Go-recorded Meiqia requests and outcomes."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import httpx
import pytest

import dex_connectors.meiqia as provider

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/meiqia/scenarios.json")
CONNECTION = sdk.ConnectionRef("meiqia", "meiqia")


def create_client(http_client: httpx.AsyncClient, recorder: conformance.ExchangeRecorder) -> provider.Client:
    """Bind the per-scenario credentials and response limit."""
    name = recorder.scenario["name"]
    token = {"getConversation-missing-token": "", "getConversation-bad-token": "invalid token"}.get(
        name, "private-token"
    )
    credentials = provider.Credentials(
        sdk.SecretString(token),
    )
    return provider.Client(
        provider.Config(max_response_bytes=16 if name == "getConversation-oversized" else 262144),
        conformance.static_credentials(CONNECTION, credentials),
        http_client,
    )


ADAPTER = conformance.PythonOperationAdapter("meiqia", CONNECTION, provider, create_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Match every Go request, output, branch, and retry decision exactly."""
    await conformance.replay(scenario, ADAPTER.invoke)
