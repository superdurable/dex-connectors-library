# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Iterable Python Flow."""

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

from dex_connectors.iterable import (
    Client,
    Config,
    Credentials,
    DeleteUserInput,
    GetUserByIDInput,
    GetUserInput,
    SubscribeUserToListInput,
    TrackEventInput,
    UnsubscribeUserFromListInput,
    UpsertUserInput,
    UserIdentity,
    UserWriteResult,
    new_connection,
)

from .flow import CONNECTION_NAME, UserInspectionFlow
from .operations import (
    DeleteUserFlow,
    GetUserByIDFlow,
    SubscribeUserToListFlow,
    TrackEventFlow,
    UnsubscribeUserFromListFlow,
    UpsertUserFlow,
)


@pytest.mark.asyncio
async def test_user_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/api/users/user@example.com"
        assert request.headers["Api-Key"] == "sample-iterable-api-key"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "user": {"email": "user@example.com", "userId": "example-user-id"},
            },
        )

    reference = ConnectionRef("iterable", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-iterable-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = UserInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"iterable-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetUserInput(email="user@example.com"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(UserIdentity).email == "user@example.com"
                assert result.single_output(UserIdentity).user_id == "example-user-id"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_iterable_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/iterable/scenarios.json"
    operations = {
        "getUserByID": "found",
        "trackEvent": "tracked",
        "subscribeUserToList": "subscribed",
        "unsubscribeUserFromList": "unsubscribed",
        "upsertUser": "updated",
        "deleteUser": "deleted",
    }
    cases = {
        "Iterable" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in operations
        and case["name"] == case["operation"] + "-" + operations[case["operation"]]
    }
    replies = {
        (case["exchanges"][0]["method"], case["exchanges"][0]["path"]): case["exchanges"][0]
        for case in cases.values()
    }
    event_ids: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Api-Key"] == "synthetic-api-key"
        path = request.url.path.removeprefix("/api")
        exchange = replies[(request.method, path)]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        if request.method == "POST":
            assert request.headers["Content-Type"] == "application/json"
            submitted = json.loads(request.content)
            expected = dict(exchange["requestBody"])
            if path == "/events/track":
                expected.pop("id")
                event_id = submitted.pop("id")
                assert isinstance(event_id, str) and event_id
                event_ids.append(event_id)
            assert submitted == expected
        if path == "/events/track" and len(event_ids) == 1:
            return httpx.Response(500)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("iterable", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (GetUserByIDFlow(connection), GetUserByIDInput, UserIdentity),
            (TrackEventFlow(connection), TrackEventInput, UserWriteResult),
            (SubscribeUserToListFlow(connection), SubscribeUserToListInput, UserWriteResult),
            (UnsubscribeUserFromListFlow(connection), UnsubscribeUserFromListInput, UserWriteResult),
            (UpsertUserFlow(connection), UpsertUserInput, UserWriteResult),
            (DeleteUserFlow(connection), DeleteUserInput, UserWriteResult),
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
                    flow_id = f"iterable-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert len(event_ids) == 2 and event_ids[0] == event_ids[1]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
