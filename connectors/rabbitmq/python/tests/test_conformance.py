# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded RabbitMQ provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.rabbitmq as rabbitmq

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/rabbitmq/scenarios.json")
CONNECTION = sdk.ConnectionRef("rabbitmq", "rabbitmq")
TEST_CREDENTIALS = rabbitmq.Credentials("observer", sdk.SecretString("sample-password"))
ADAPTER = conformance.PythonOperationAdapter(
    "rabbitmq",
    CONNECTION,
    rabbitmq,
    lambda http_client, recorder: rabbitmq.Client(
        rabbitmq.Config(management_url="http://127.0.0.1:8848"),
        sdk.StaticCredentialProvider({})
        if recorder.scenario["name"].endswith("-credentials-unavailable")
        else conformance.static_credentials(CONNECTION, TEST_CREDENTIALS),
        http_client,
    ),
    with_context=True,
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="")
