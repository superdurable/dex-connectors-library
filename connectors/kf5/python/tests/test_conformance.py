# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded KF5 provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import httpx
import pytest

import dex_connectors.kf5 as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/kf5/scenarios.json")
CONNECTION = sdk.ConnectionRef("kf5", "kf5")


def create_client(http_client: httpx.AsyncClient, recorder: conformance.ExchangeRecorder) -> connector.Client:
    """Bind the per-scenario credentials and response limit."""
    name = recorder.scenario["name"]
    token = {"getTicket-missing-token": "", "getTicket-bad-token": "invalid token"}.get(name, "private-token")
    credentials = connector.Credentials(
        "a.b" if name == "getTicket-invalid-tenant" else "sample",
        sdk.SecretString("x@y@z" if name == "getTicket-invalid-email" else "agent@example.com"),
        sdk.SecretString(token),
    )
    return connector.Client(
        connector.Config(max_response_bytes=16 if name == "getTicket-oversized" else 262144),
        conformance.static_credentials(CONNECTION, credentials),
        http_client,
    )


ADAPTER = conformance.PythonOperationAdapter("kf5", CONNECTION, connector, create_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare provider requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke)
