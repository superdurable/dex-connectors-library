# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Basecamp provider scenarios."""

import json
import sys
from importlib.resources import files
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.basecamp as basecamp

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

FACTORIES = json.loads(files(basecamp).joinpath("dex-connector.json").read_bytes())["factories"]
OPERATIONS = {factory["operationId"] for factory in FACTORIES}
SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/basecamp/scenarios.json")
    if scenario["operation"] in OPERATIONS
]
CONNECTION = sdk.ConnectionRef("basecamp", "basecamp")
ADAPTER = conformance.PythonOperationAdapter(
    "basecamp",
    CONNECTION,
    basecamp,
    lambda http_client, recorder: basecamp.Client(
        basecamp.Config(
            api_base_url="http://127.0.0.1:8848",
            base_url="http://127.0.0.1:8848",
            max_response_bytes=16
            if str(recorder.scenario["name"]).startswith("listAccounts-oversized")
            or str(recorder.scenario["name"]).endswith("-ack-too-large")
            else 1_048_576,
        ),
        conformance.static_credentials(
            CONNECTION,
            basecamp.Credentials(
                "synthetic-client-id",
                sdk.SecretString("synthetic-client-secret"),
                sdk.SecretString("test-basecamp-token"),
                sdk.SecretString(
                    ""
                    if recorder.scenario["name"].endswith("-credential-missing")
                    else "synthetic-refresh-token"
                ),
            ),
        ),
        http_client,
    ),
    with_context=True,
    input_types={
        "updateTodo": basecamp.UpdateTodoInput,
        "updateScheduleEntry": basecamp.UpdateScheduleEntryInput,
        "updateProject": basecamp.UpdateProjectInput,
        "updateTodoList": basecamp.UpdateTodoListInput,
        "updateMessage": basecamp.UpdateMessageInput,
        "publishMessage": basecamp.GetMessageInput,
        "grantProjectAccess": basecamp.ProjectPersonAccessInput,
        "revokeProjectAccess": basecamp.ProjectPersonAccessInput,
        "archiveProject": basecamp.GetProjectInput,
        "unarchiveProject": basecamp.GetProjectInput,
        "trashProject": basecamp.GetProjectInput,
        "pinMessage": basecamp.GetMessageInput,
        "unpinMessage": basecamp.GetMessageInput,
        "trashMessage": basecamp.GetMessageInput,
        "completeTodo": basecamp.GetTodoInput,
        "uncompleteTodo": basecamp.GetTodoInput,
        "trashTodo": basecamp.GetTodoInput,
        "trashTodoList": basecamp.GetTodoListInput,
        "trashScheduleEntry": basecamp.GetScheduleEntryInput,
        "repositionTodo": basecamp.RepositionTodoInput,
        "repositionTodoList": basecamp.RepositionTodoListInput,
    },
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="")
