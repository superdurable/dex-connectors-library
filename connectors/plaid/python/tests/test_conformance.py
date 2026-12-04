# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Plaid provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.plaid as plaid

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/plaid/scenarios.json")
CONNECTION = sdk.ConnectionRef("plaid", "plaid")
TEST_CREDENTIALS = plaid.Credentials(
    sdk.SecretString("sample-plaid-client-id"),
    sdk.SecretString("sample-plaid-secret"),
    sdk.SecretString("sample-plaid-access-token"),
)
ADAPTER = conformance.PythonOperationAdapter(
    "plaid",
    CONNECTION,
    plaid,
    lambda http_client, recorder: plaid.Client(
        plaid.Config(
            base_url="http://127.0.0.1:8848/api",
            max_response_bytes=12 if recorder.scenario["name"].endswith("-over-limit") else 1048576,
        ),
        sdk.StaticCredentialProvider(
            {}
            if recorder.scenario["name"].endswith("-missing-credentials")
            else {CONNECTION: TEST_CREDENTIALS}
        ),
        http_client,
    ),
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="/api")
