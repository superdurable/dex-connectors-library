# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Braze Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.braze import (
    CampaignsList,
    CanvasesList,
    Client,
    Config,
    Credentials,
    DeleteUserProfileInput,
    GetUserProfileInput,
    ListCampaignsInput,
    ListCanvasesInput,
    ListSegmentsInput,
    SegmentsList,
    TargetedSendResult,
    TriggerCampaignSendInput,
    TriggerCanvasSendInput,
    UpdateUserProfileInput,
    UserDeleteResult,
    UserProfile,
    UserWriteResult,
    new_connection,
)

from .flow import CONNECTION_NAME, ProfileInspectionFlow
from .operations import (
    DeleteUserProfileFlow,
    ListCampaignsFlow,
    ListCanvasesFlow,
    ListSegmentsFlow,
    TriggerCampaignSendFlow,
    TriggerCanvasSendFlow,
    UpdateUserProfileFlow,
)


@pytest.mark.asyncio
async def test_profile_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "message": "success",
                "users": [{"external_id": "sample-user-1", "email": "reader@example.com"}],
            },
        )

    reference = ConnectionRef("braze", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-rest-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ProfileInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"braze-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetUserProfileInput(external_id="sample-user-1"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(UserProfile).external_id == "sample-user-1"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_braze_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/braze/scenarios.json"
    operations = [
        "updateUserProfile",
        "deleteUserProfile",
        "listCampaigns",
        "listCanvases",
        "listSegments",
        "triggerCampaignSend",
        "triggerCanvasSend",
    ]
    cases = {
        "Braze" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in operations and case["name"] == case["operation"] + "-success"
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    received = []

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = replies[(request.method, request.url.path)]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        body = json.loads(request.content) if request.content else None
        assert body == exchange.get("requestBody")
        received.append((request.method, request.url.path))
        if request.url.path == "/campaigns/trigger/send" and received.count(("POST", request.url.path)) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("braze", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-rest-key"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (UpdateUserProfileFlow(connection), UpdateUserProfileInput, UserWriteResult),
            (DeleteUserProfileFlow(connection), DeleteUserProfileInput, UserDeleteResult),
            (ListCampaignsFlow(connection), ListCampaignsInput, CampaignsList),
            (ListCanvasesFlow(connection), ListCanvasesInput, CanvasesList),
            (ListSegmentsFlow(connection), ListSegmentsInput, SegmentsList),
            (TriggerCampaignSendFlow(connection), TriggerCampaignSendInput, TargetedSendResult),
            (TriggerCanvasSendFlow(connection), TriggerCanvasSendInput, TargetedSendResult),
        ]
        registry = dex.Registry([flow for flow, _, _ in flows], allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, input_type, output_type in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"braze-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, ("POST", "/campaigns/trigger/send")])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
