# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay exact Go-recorded Gowu requests and outcomes."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.gowu as provider

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/gowu/scenarios.json")
CONNECTION = sdk.ConnectionRef("gowu", "gowu")


def create_client(http_client: object, recorder: conformance.ExchangeRecorder) -> provider.Client:
    """Bind inert fixture credentials, including the missing-credential case."""
    import httpx

    assert isinstance(http_client, httpx.AsyncClient)
    name = recorder.scenario["name"]
    key = "" if name.endswith("-defect") else "REDACTED_GOWU_APP_KEY"
    if name.endswith("-wide-key"):
        key = "界" * 43
    credentials = provider.Credentials(
        key,
        sdk.SecretString("REDACTED_GOWU_SECRET"),
    )
    import hashlib
    from datetime import datetime

    fixed_clock = datetime.fromisoformat(recorder.scenario["fixedClock"].replace("Z", "+00:00"))
    def nonce() -> bytes:
        if name.endswith("-nonce-unavailable"):
            raise OSError("test entropy unavailable")
        return hashlib.sha256(recorder.scenario["randomSeed"].encode() + bytes(8)).digest()[:16]

    return provider.Client(
        provider.Config(max_response_bytes=16) if name.endswith("-oversize") else provider.Config(),
        conformance.static_credentials(CONNECTION, credentials),
        http_client,
        clock=lambda: fixed_clock,
        nonce=nonce,
    )


ADAPTER = conformance.PythonOperationAdapter("gowu", CONNECTION, provider, create_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Match every Go request, output, branch, and retry decision exactly."""
    await conformance.replay(scenario, ADAPTER.invoke)
