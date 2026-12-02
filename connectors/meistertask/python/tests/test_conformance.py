# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded MeisterTask provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.meistertask as meistertask

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

OPERATIONS = {
    "updateChecklistItem",
    "deleteChecklistItem",
    "updateChecklist",
    "deleteChecklist",
    "removeTaskLabel",
    "deleteComment",
    "updateSection",
    "updateProject",
    "updateTask",

    "getChecklist",
    "getChecklistItem",
    "getComment",
    "getProject",
    "getSection",
    "getTask",
    "listChecklistItems",
    "listComments",
    "listProjectLabels",
    "listProjects",
    "listSections",
    "listTaskChecklists",
    "listTaskLabels",
    "listTasks",
}
SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/meistertask/scenarios.json")
    if scenario["operation"] in OPERATIONS
]
CONNECTION = sdk.ConnectionRef("meistertask", "meistertask")
TEST_CREDENTIALS = meistertask.Credentials(sdk.SecretString("sample-meistertask-api-token"))
ADAPTER = conformance.PythonOperationAdapter(
    "meistertask",
    CONNECTION,
    meistertask,
    lambda http_client, _recorder: meistertask.Client(
        meistertask.Config(base_url="http://127.0.0.1:8848/api"),
        conformance.static_credentials(CONNECTION, TEST_CREDENTIALS),
        http_client,
    ),
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="/api")
