# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded TiankeChat provider scenarios."""

import sys
from datetime import datetime
from pathlib import Path

import dex_connectors.sdk as sdk
import httpx
import pytest

import dex_connectors.tiankechat as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/tiankechat/scenarios.json")
CONNECTION = sdk.ConnectionRef("tiankechat", "tiankechat")


def create_client(http_client: httpx.AsyncClient, recorder: conformance.ExchangeRecorder) -> connector.Client:
    """Construct a credential-safe TiankeChat client for each Go recording."""
    credentials = connector.Credentials(
        app_id="ap_" if recorder.scenario["name"].endswith("-short-app-id") else "ap_REDACTED_APP_ID",
        app_secret=sdk.SecretString(
            "" if recorder.scenario["name"].endswith("-missing-credentials") else "tks_REDACTED_APP_SECRET"
        ),
    )
    random_source = conformance.SyntheticRandomSource(recorder.scenario["randomSeed"])
    fixed_clock = datetime.fromisoformat(recorder.scenario["fixedClock"].replace("Z", "+00:00"))
    return connector.Client(
        connector.Config(max_response_bytes=4)
        if recorder.scenario["name"].endswith("-oversize")
        else connector.Config(),
        conformance.static_credentials(CONNECTION, credentials),
        http_client,
        clock=lambda: fixed_clock,
        random_bytes=(lambda size: b"")
        if recorder.scenario["name"].endswith("-nonce-unavailable")
        else random_source.read,
    )


ADAPTER = conformance.PythonOperationAdapter("tiankechat", CONNECTION, connector, create_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare exact provider requests, branches, retries, and outputs with Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
