# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded OpenAI Responses through the existing Python port."""

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest

import dex_connectors.openai as openai
from dex_connectors import sdk

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/openai/scenarios.json")
CONNECTION = sdk.ConnectionRef("openai", "openai")
RESOURCE_ADAPTER = conformance.PythonOperationAdapter(
    "openai",
    CONNECTION,
    openai,
    lambda http_client, _recorder: openai.Client(
        openai.Config(endpoint="http://127.0.0.1:12345/v1"),
        conformance.static_credentials(CONNECTION, openai.Credentials(sdk.SecretString("test-secret-key"))),
        http_client,
    ),
    with_context=True,
    decode_input_with_dex=True,
    input_types={
        "deleteResponse": openai.DeleteResponseRequest,
        "createConversation": openai.CreateConversationRequest,
        "retrieveConversation": openai.ConversationIDRequest,
        "updateConversation": openai.UpdateConversationRequest,
        "deleteConversation": openai.ConversationIDRequest,
        "listFiles": openai.ListFilesRequest,
        "deleteFile": openai.FileIDRequest,
    },
)


async def invoke_openai(
    scenario: dict[str, Any], recorder: conformance.ExchangeRecorder, context: conformance.HeartbeatContext
) -> object:
    """Construct a real operation and use the SDK mutation path."""
    if scenario["operation"] not in {"createResponse", "retrieveResponse"}:
        return await RESOURCE_ADAPTER.invoke(scenario, recorder, context)
    async with httpx.AsyncClient(transport=httpx.MockTransport(recorder.answer)) as http_client:
        client = openai.Client(
            openai.Config(endpoint="http://127.0.0.1:12345/v1"),
            conformance.static_credentials(
                CONNECTION, openai.Credentials(sdk.SecretString("test-secret-key"))
            ),
            http_client,
        )
        operation_name = scenario["operation"]
        request = scenario["input"]
        send_cap = (
            conformance.production_send_cap_arguments(client.create_response().definition())
            if operation_name == "createResponse"
            else {}
        )
        call = sdk.Call(
            sdk.CallID(scenario["callId"]),
            CONNECTION,
            sdk.OperationRef("openai", operation_name),
            sdk.IdempotencyKey(""),
            context=context,
            **send_cap,
        )  # type: ignore[arg-type]
        if operation_name == "createResponse":
            structured = request.get("StructuredOutput")
            output = (
                openai.StructuredOutput(
                    name=structured["name"],
                    description=structured.get("description", ""),
                    schema=structured["schema"],
                    strict=structured["strict"],
                )
                if structured
                else None
            )
            create_request = openai.CreateRequest(
                input=request.get("Input"),
                model=request.get("Model", ""),
                instructions=request.get("Instructions", ""),
                structured_output=output,
            )
            return await conformance.invoke_production_mutation(
                client.create_response(), call, create_request, scenario["idempotencyKey"]
            )
        return await client.retrieve_response().invoke(
            call, openai.RetrieveRequest(response_id=request["ResponseID"])
        )


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, Any]) -> None:
    """Compare provider requests, checkpoints, and outcomes to the Go recording."""
    recorder = conformance.ExchangeRecorder(scenario, scenario["callId"], "/v1")
    context = conformance.HeartbeatContext(
        scenario.get("priorHeartbeat"), scenario_name=scenario["name"], call_id=scenario["callId"]
    )
    if scenario["name"].endswith("-deadline"):
        context.deadline = datetime.now(UTC) + timedelta(seconds=6)
    for intermediate in scenario.get("intermediate", []):
        context.has_written_heartbeat = False
        attempt = await invoke_openai(scenario, recorder, context)
        conformance.assert_attempt(attempt, {"retry": True, "uncertain": False, "branch": "", **intermediate})
        assert recorder.request_count == intermediate["exchangeCount"]
        assert context.has_written_heartbeat == ("heartbeat" in intermediate)
        if "heartbeat" in intermediate:
            conformance.assert_recorded_heartbeat(scenario["name"], context, intermediate["heartbeat"])
        context.attempt += 1
    context.has_written_heartbeat = False
    attempt = await invoke_openai(scenario, recorder, context)
    recorder.assert_complete()
    conformance.assert_attempt(attempt, scenario["expected"])
    expected = scenario["expected"]
    assert context.has_written_heartbeat == ("heartbeat" in expected)
    if "heartbeat" in expected:
        conformance.assert_recorded_heartbeat(scenario["name"], context, expected["heartbeat"])
