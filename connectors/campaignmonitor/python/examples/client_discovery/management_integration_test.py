# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Campaign Monitor campaign, segment, list, and subscriber Flows."""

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

from dex_connectors.campaignmonitor import (
    CampaignIdentity,
    CampaignsPage,
    CampaignSummary,
    Client,
    Config,
    CreateDraftCampaignInput,
    CreateListInput,
    CreateSegmentInput,
    Credentials,
    DeleteCampaignInput,
    DeleteListInput,
    DeleteSegmentInput,
    DeleteSubscriberInput,
    GetCampaignSummaryInput,
    GetListInput,
    GetSegmentInput,
    GetSubscriberInput,
    ListCampaignsInput,
    ListIdentity,
    ListProfile,
    ListSegmentsInput,
    ListSubscriberListsInput,
    ListSubscribersInput,
    SegmentIdentity,
    SegmentProfile,
    SegmentsList,
    SendCampaignInput,
    SendCampaignPreviewInput,
    SubscriberIdentity,
    SubscriberLists,
    SubscriberProfile,
    SubscribersPage,
    UnscheduleCampaignInput,
    UnsubscribeSubscriberInput,
    UpdateListInput,
    UpdateSegmentInput,
    UpdateSubscriberInput,
    UpsertSubscriberInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateDraftCampaignFlow,
    CreateListFlow,
    CreateSegmentFlow,
    DeleteCampaignFlow,
    DeleteListFlow,
    DeleteSegmentFlow,
    DeleteSubscriberFlow,
    GetCampaignSummaryFlow,
    GetListFlow,
    GetSegmentFlow,
    GetSubscriberFlow,
    ListCampaignsFlow,
    ListSegmentsFlow,
    ListSubscriberListsFlow,
    ListSubscribersFlow,
    SendCampaignFlow,
    SendCampaignPreviewFlow,
    UnscheduleCampaignFlow,
    UnsubscribeSubscriberFlow,
    UpdateListFlow,
    UpdateSegmentFlow,
    UpdateSubscriberFlow,
    UpsertSubscriberFlow,
)


@pytest.mark.asyncio
async def test_campaignmonitor_management_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including confirmation before repeating ambiguous campaign writes."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/campaignmonitor/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listCampaigns": "listCampaigns-sent",
        "getCampaignSummary": "getCampaignSummary-success",
        "createDraftCampaign": "createDraftCampaign-confirm-unknown-write",
        "sendCampaign": "sendCampaign-confirm-unknown-write",
        "sendCampaignPreview": "sendCampaignPreview-acknowledged",
        "unscheduleCampaign": "unscheduleCampaign-acknowledged",
        "deleteCampaign": "deleteCampaign-acknowledged",
        "listSegments": "listSegments-success",
        "getSegment": "getSegment-success",
        "createSegment": "createSegment-success",
        "updateSegment": "updateSegment-clear-rules",
        "deleteSegment": "deleteSegment-acknowledged",
        "getList": "getList-success",
        "createList": "createList-success",
        "updateList": "updateList-acknowledged",
        "deleteList": "deleteList-acknowledged",
        "listSubscribers": "listSubscribers-exact-page-integers",
        "listSubscriberLists": "listSubscriberLists-success",
        "getSubscriber": "getSubscriber-success",
        "upsertSubscriber": "upsertSubscriber-success",
        "updateSubscriber": "updateSubscriber-success",
        "deleteSubscriber": "deleteSubscriber-success",
        "unsubscribeSubscriber": "unsubscribeSubscriber-alreadyUnsubscribed",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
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
    reference = ConnectionRef("campaignmonitor", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListCampaignsFlow(connection), ListCampaignsInput, CampaignsPage, "listCampaigns"),
            (
                GetCampaignSummaryFlow(connection),
                GetCampaignSummaryInput,
                CampaignSummary,
                "getCampaignSummary",
            ),
            (
                CreateDraftCampaignFlow(connection),
                CreateDraftCampaignInput,
                CampaignIdentity,
                "createDraftCampaign",
            ),
            (SendCampaignFlow(connection), SendCampaignInput, CampaignIdentity, "sendCampaign"),
            (
                SendCampaignPreviewFlow(connection),
                SendCampaignPreviewInput,
                CampaignIdentity,
                "sendCampaignPreview",
            ),
            (
                UnscheduleCampaignFlow(connection),
                UnscheduleCampaignInput,
                CampaignIdentity,
                "unscheduleCampaign",
            ),
            (DeleteCampaignFlow(connection), DeleteCampaignInput, CampaignIdentity, "deleteCampaign"),
            (ListSegmentsFlow(connection), ListSegmentsInput, SegmentsList, "listSegments"),
            (GetSegmentFlow(connection), GetSegmentInput, SegmentProfile, "getSegment"),
            (CreateSegmentFlow(connection), CreateSegmentInput, SegmentIdentity, "createSegment"),
            (UpdateSegmentFlow(connection), UpdateSegmentInput, SegmentIdentity, "updateSegment"),
            (DeleteSegmentFlow(connection), DeleteSegmentInput, SegmentIdentity, "deleteSegment"),
            (GetListFlow(connection), GetListInput, ListProfile, "getList"),
            (CreateListFlow(connection), CreateListInput, ListIdentity, "createList"),
            (UpdateListFlow(connection), UpdateListInput, ListIdentity, "updateList"),
            (DeleteListFlow(connection), DeleteListInput, ListIdentity, "deleteList"),
            (ListSubscribersFlow(connection), ListSubscribersInput, SubscribersPage, "listSubscribers"),
            (
                ListSubscriberListsFlow(connection),
                ListSubscriberListsInput,
                SubscriberLists,
                "listSubscriberLists",
            ),
            (GetSubscriberFlow(connection), GetSubscriberInput, SubscriberProfile, "getSubscriber"),
            (UpsertSubscriberFlow(connection), UpsertSubscriberInput, SubscriberIdentity, "upsertSubscriber"),
            (UpdateSubscriberFlow(connection), UpdateSubscriberInput, SubscriberIdentity, "updateSubscriber"),
            (DeleteSubscriberFlow(connection), DeleteSubscriberInput, SubscriberIdentity, "deleteSubscriber"),
            (
                UnsubscribeSubscriberFlow(connection),
                UnsubscribeSubscriberInput,
                SubscriberIdentity,
                "unsubscribeSubscriber",
            ),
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
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"campaignmonitor-python-{operation}-{uuid4().hex}"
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
