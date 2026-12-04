# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Drip resource and tracking Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.drip import (
    CampaignIdentityInput,
    CampaignMetadata,
    CampaignsPage,
    CampaignState,
    CampaignSubscriptionsPage,
    Client,
    Config,
    Credentials,
    DeletedSubscriber,
    DeleteSubscriberInput,
    ListCampaignsInput,
    ListCampaignSubscribersInput,
    ListSubscribersInput,
    SubscriberCampaignIdentityInput,
    SubscriberIdentityInput,
    SubscriberMetadata,
    SubscribersPage,
    SubscribeToCampaignInput,
    UpsertSubscriberInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    ActivateCampaignFlow,
    DeleteSubscriberFlow,
    GetCampaignFlow,
    ListCampaignsFlow,
    ListCampaignSubscribersFlow,
    ListSubscriberCampaignSubscriptionsFlow,
    ListSubscribersFlow,
    PauseCampaignFlow,
    RemoveSubscriberFromCampaignFlow,
    SubscribeToCampaignFlow,
    UnsubscribeSubscriberFromAllFlow,
    UpsertSubscriberFlow,
)


@pytest.mark.asyncio
async def test_drip_resource_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including read-back after an ambiguous subscription."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/drip/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listCampaigns": "listCampaigns-listed",
        "getCampaign": "getCampaign-found",
        "activateCampaign": "activateCampaign-already-active",
        "pauseCampaign": "pauseCampaign-already-paused",
        "listCampaignSubscribers": "listCampaignSubscribers-success",
        "listSubscriberCampaignSubscriptions": "listSubscriberCampaignSubscriptions-success",
        "subscribeToCampaign": "subscribeToCampaign-success",
        "removeSubscriberFromCampaign": "removeSubscriberFromCampaign-success",
        "unsubscribeSubscriberFromAll": "unsubscribeSubscriberFromAll-success",
        "listSubscribers": "listSubscribers-exact-pagination",
        "upsertSubscriber": "upsertSubscriber-success",
        "deleteSubscriber": "deleteSubscriber-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    missing_subscriber = next(
        case["exchanges"][0] for case in scenarios if case["name"] == "subscribeToCampaign-uncertain-cap"
    )
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == "/v2" + exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("drip", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/v2"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListCampaignsFlow(connection), ListCampaignsInput, CampaignsPage, "listCampaigns"),
            (GetCampaignFlow(connection), CampaignIdentityInput, CampaignMetadata, "getCampaign"),
            (ActivateCampaignFlow(connection), CampaignIdentityInput, CampaignState, "activateCampaign"),
            (PauseCampaignFlow(connection), CampaignIdentityInput, CampaignState, "pauseCampaign"),
            (
                ListCampaignSubscribersFlow(connection),
                ListCampaignSubscribersInput,
                SubscribersPage,
                "listCampaignSubscribers",
            ),
            (
                ListSubscriberCampaignSubscriptionsFlow(connection),
                SubscriberIdentityInput,
                CampaignSubscriptionsPage,
                "listSubscriberCampaignSubscriptions",
            ),
            (
                SubscribeToCampaignFlow(connection),
                SubscribeToCampaignInput,
                SubscriberMetadata,
                "subscribeToCampaign",
            ),
            (
                RemoveSubscriberFromCampaignFlow(connection),
                SubscriberCampaignIdentityInput,
                SubscriberMetadata,
                "removeSubscriberFromCampaign",
            ),
            (
                UnsubscribeSubscriberFromAllFlow(connection),
                SubscriberIdentityInput,
                SubscriberMetadata,
                "unsubscribeSubscriberFromAll",
            ),
            (ListSubscribersFlow(connection), ListSubscribersInput, SubscribersPage, "listSubscribers"),
            (UpsertSubscriberFlow(connection), UpsertSubscriberInput, SubscriberMetadata, "upsertSubscriber"),
            (DeleteSubscriberFlow(connection), DeleteSubscriberInput, DeletedSubscriber, "deleteSubscriber"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as dex_client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, operation in flows:
                    case = cases[operation]
                    if operation == "subscribeToCampaign":
                        pending.append({**case["exchanges"][0], "status": 500, "headers": {}, "body": ""})
                        pending.append(missing_subscriber)
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"drip-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
