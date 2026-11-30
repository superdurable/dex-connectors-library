# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Basecamp provider scenarios."""

import asyncio
import json
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from importlib.resources import files
from pathlib import Path

import dex_connectors.sdk as sdk
import httpx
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
        "createProject": basecamp.CreateProjectInput,
        "createTodoList": basecamp.CreateTodoListInput,
        "createTodo": basecamp.CreateTodoInput,
        "createMessage": basecamp.CreateMessageInput,
        "createScheduleEntry": basecamp.CreateScheduleEntryInput,
        "enrollPerson": basecamp.EnrollPersonInput,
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


class _StalledBody(httpx.AsyncByteStream):
    async def __aiter__(self) -> AsyncIterator[bytes]:
        yield b"{"
        await asyncio.Event().wait()


@pytest.mark.parametrize(
    "status,kind,state",
    [
        (201, sdk.FailureKind.TRANSPORT, "claimed"),
        (429, sdk.FailureKind.RATE_LIMIT, "canResend"),
        (503, sdk.FailureKind.AVAILABILITY, "canResend"),
    ],
)
async def test_creation_write_deadline_after_headers(status: int, kind: sdk.FailureKind, state: str) -> None:
    """Keep the status, retry delay, and dispatch evidence when the body exceeds the write window."""
    source = next(c for c in SCENARIOS if c["name"] == "createProject-success")
    call_id = sdk.CallID(source["callId"])
    context = conformance.HeartbeatContext(call_id=str(call_id))
    context.deadline = datetime.now(UTC) + timedelta(milliseconds=350)
    call = sdk.Call(
        call_id, CONNECTION, sdk.OperationRef("basecamp", "createProject"), context=context, max_sends=3
    )

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, headers={"Retry-After": "2"}, stream=_StalledBody())

    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as transport:
        credentials = basecamp.Credentials(
            "client", sdk.SecretString("secret"), sdk.SecretString("test-token"), sdk.SecretString("refresh")
        )
        client = basecamp.Client(
            basecamp.Config(api_base_url="http://127.0.0.1:12345"),
            conformance.static_credentials(CONNECTION, credentials),
            transport,
        )
        outcome = await client.create_project().invoke(call, basecamp.CreateProjectInput("123", "Project"))
    assert outcome.kind == "retry" and outcome.failure and outcome.failure.kind == kind
    assert outcome.retry_after_seconds == 2
    assert context.heartbeat_payload["singleDispatchMarkers"][str(call_id)]["state"] == state
