# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded resend provider exchanges."""

import json
import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.resend as connector

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

DECLARED = {
    factory["operationId"]
    for factory in json.loads((Path(connector.__file__).parent / "dex-connector.json").read_text())[
        "factories"
    ]
}
SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/resend/scenarios.json")
    if scenario["operation"] in DECLARED
]
assert {scenario["operation"] for scenario in SCENARIOS} == DECLARED
CONNECTION = sdk.ConnectionRef("resend", "resend")
ADAPTER = conformance.PythonOperationAdapter(
    "resend",
    CONNECTION,
    connector,
    lambda http_client, recorder: connector.Client(
        connector.Config(
            base_url="http://127.0.0.1:12345",
            max_response_bytes=16 if recorder.scenario["name"].endswith("-smallLimit") else 0,
        ),
        conformance.static_credentials(
            CONNECTION, connector.Credentials(api_key=sdk.SecretString("test-secret-token"))
        ),
        http_client,
    ),
    with_context=True,
    decode_input_with_dex=True,
    input_types={
        "addInboxThreadLabels": connector.ChangeInboxThreadLabelsInput,
        "setInboxThreadLabels": connector.ChangeInboxThreadLabelsInput,
        "addContactToSegment": connector.ContactSegmentInput,
        "removeContactFromSegment": connector.ContactSegmentInput,
    },
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare provider requests and SDK outcomes with Go."""
    await conformance.replay(scenario, ADAPTER.invoke)
