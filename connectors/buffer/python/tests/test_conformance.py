# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Buffer provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.buffer as buffer

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/buffer/scenarios.json")
CONNECTION = sdk.ConnectionRef("buffer", "buffer")
TEST_CREDENTIALS = buffer.Credentials(sdk.SecretString("sample-api-key"))
ADAPTER = conformance.PythonOperationAdapter(
    "buffer",
    CONNECTION,
    buffer,
    lambda http_client, recorder: buffer.Client(
        buffer.Config(base_url="http://127.0.0.1:8848"),
        conformance.static_credentials(CONNECTION, TEST_CREDENTIALS)
        if recorder.scenario["name"] != "listOrganizations-credentials-unavailable"
        else sdk.StaticCredentialProvider({}),
        http_client,
    ),
    with_context=True,
    decode_input_with_dex=True,
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="")
