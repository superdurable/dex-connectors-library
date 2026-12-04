# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Amazon SNS provider scenarios."""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.amazon_sns as amazon_sns

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

PACKAGE_MANIFEST = json.loads(
    (ROOT / "connectors/amazon/sns/python/src/dex_connectors/amazon_sns/dex-connector.json").read_text()
)
SUPPORTED_OPERATIONS = {
    factory["operationId"] for factory in PACKAGE_MANIFEST["factories"] if "operationId" in factory
}
SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/amazon/sns/scenarios.json")
    if scenario["operation"] in SUPPORTED_OPERATIONS
]
CONNECTION = sdk.ConnectionRef("amazon-sns", "amazon-sns")
TEST_CREDENTIALS = amazon_sns.Credentials(
    sdk.SecretString("AKIASNSCONNECTOR"), sdk.SecretString("sns-test-secret"), sdk.SecretString("")
)
ADAPTER = conformance.PythonOperationAdapter(
    "amazon-sns",
    CONNECTION,
    amazon_sns,
    lambda http_client, _recorder: amazon_sns.Client(
        amazon_sns.Config(endpoint="http://127.0.0.1:12345", region="eu-west-1"),
        conformance.static_credentials(CONNECTION, TEST_CREDENTIALS),
        http_client,
        now=lambda: datetime(2026, 10, 30, tzinfo=UTC),
    ),
    with_context=True,
    input_types={
        "deleteTopic": amazon_sns.TopicARNInput,
        "getTopicAttributes": amazon_sns.TopicARNInput,
        "getSubscriptionAttributes": amazon_sns.SubscriptionARNInput,
        "unsubscribeEndpoint": amazon_sns.SubscriptionARNInput,
    },
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="")
