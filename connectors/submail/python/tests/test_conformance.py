# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded Submail provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.submail as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/submail/scenarios.json")
CONNECTION = sdk.ConnectionRef("submail", "submail")


def make_client(client: object, recorder: conformance.ExchangeRecorder) -> connector.Client:
    """Build the Query using synthetic recorded credentials."""
    name = recorder.scenario["name"]
    config = (
        connector.Config(max_response_bytes=16)
        if name.startswith("getSMSBalance-oversized")
        else connector.Config()
    )
    credentials = connector.Credentials(
        "" if name.endswith("-defect") else "test-app-id",
        sdk.SecretString("" if name.endswith("-defect") else "test-app-key"),
    )
    if name.endswith("-encoded-form"):
        credentials = connector.Credentials("app+20%", sdk.SecretString("test&key+中文="))
    return connector.Client(config, conformance.static_credentials(CONNECTION, credentials), client)


ADAPTER = conformance.PythonOperationAdapter("submail", CONNECTION, connector, make_client)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare provider requests and decisions with Go."""
    await conformance.replay(scenario, ADAPTER.invoke)


async def test_project_settings_accept_host_roots_and_manifest_defaults() -> None:
    """Match the Go host-root and zero-value settings used by Dex Web connections."""
    credentials = conformance.static_credentials(
        CONNECTION, connector.Credentials("test-app-id", sdk.SecretString("test-app-key"))
    )
    for config, expected_url, expected_limit in [
        (connector.Config("", 0, 0), "https://api-v4.mysubmail.com", 4096),
        (connector.Config("http://127.0.0.1:8080/", 1, 17 << 20), "http://127.0.0.1:8080", 17 << 20),
    ]:
        client = connector.Client(config, credentials)
        try:
            assert client.base_url == expected_url
            assert client.max_response_bytes == expected_limit
        finally:
            await client.aclose()
    with pytest.raises(ValueError):
        connector.Client(connector.Config(base_url="https://example.org/sms"), credentials)
