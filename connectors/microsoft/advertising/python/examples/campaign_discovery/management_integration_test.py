# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Microsoft Advertising management operations through a real Dex Worker."""

import asyncio
import json
import os
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.microsoft_advertising import (
    AdGroupMutationResult,
    AdGroupsPage,
    AdGroupSummary,
    AdMutationResult,
    AdsPage,
    AdSummary,
    CampaignMutationResult,
    CampaignSummary,
    Client,
    Config,
    CreateAdGroupInput,
    CreateCampaignInput,
    CreateKeywordInput,
    CreateResponsiveSearchAdInput,
    Credentials,
    DeleteAdGroupInput,
    DeleteAdInput,
    DeleteCampaignInput,
    DeleteKeywordInput,
    GetAdGroupInput,
    GetAdInput,
    GetCampaignInput,
    GetKeywordInput,
    KeywordMutationResult,
    KeywordsPage,
    KeywordSummary,
    ListAdGroupsInput,
    ListAdsInput,
    ListKeywordsInput,
    UpdateAdGroupInput,
    UpdateAdInput,
    UpdateCampaignInput,
    UpdateKeywordInput,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CreateAdGroupFlow,
    CreateCampaignFlow,
    CreateKeywordFlow,
    CreateResponsiveSearchAdFlow,
    DeleteAdFlow,
    DeleteAdGroupFlow,
    DeleteCampaignFlow,
    DeleteKeywordFlow,
    GetAdFlow,
    GetAdGroupFlow,
    GetCampaignFlow,
    GetKeywordFlow,
    ListAdGroupsFlow,
    ListAdsFlow,
    ListKeywordsFlow,
    UpdateAdFlow,
    UpdateAdGroupFlow,
    UpdateCampaignFlow,
    UpdateKeywordFlow,
)

ROOT = Path(__file__).parents[6]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_microsoft_advertising_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Microsoft Advertising creation through Dex."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/microsoft/advertising/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("microsoft-advertising", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client-id",
        SecretString("synthetic-client-secret"),
        SecretString("test-developer-token"),
        SecretString("test-microsoft-advertising-token"),
        SecretString("synthetic-refresh-token"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848", customer_id="73456"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create_campaign = CreateCampaignFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListAdsFlow(connection), ListAdsInput, AdsPage, "listAds-success"),
            (GetAdFlow(connection), GetAdInput, AdSummary, "getAd-success"),
            (
                CreateResponsiveSearchAdFlow(connection),
                CreateResponsiveSearchAdInput,
                AdMutationResult,
                "createResponsiveSearchAd-success",
            ),
            (UpdateAdFlow(connection), UpdateAdInput, AdMutationResult, "updateAd-success"),
            (DeleteAdFlow(connection), DeleteAdInput, AdMutationResult, "deleteAd-success"),
            (ListKeywordsFlow(connection), ListKeywordsInput, KeywordsPage, "listKeywords-success"),
            (GetKeywordFlow(connection), GetKeywordInput, KeywordSummary, "getKeyword-success"),
            (
                CreateKeywordFlow(connection),
                CreateKeywordInput,
                KeywordMutationResult,
                "createKeyword-success",
            ),
            (
                UpdateKeywordFlow(connection),
                UpdateKeywordInput,
                KeywordMutationResult,
                "updateKeyword-success",
            ),
            (
                DeleteKeywordFlow(connection),
                DeleteKeywordInput,
                KeywordMutationResult,
                "deleteKeyword-success",
            ),
            (ListAdGroupsFlow(connection), ListAdGroupsInput, AdGroupsPage, "listAdGroups-success"),
            (GetAdGroupFlow(connection), GetAdGroupInput, AdGroupSummary, "getAdGroup-success"),
            (
                CreateAdGroupFlow(connection),
                CreateAdGroupInput,
                AdGroupMutationResult,
                "createAdGroup-success",
            ),
            (
                UpdateAdGroupFlow(connection),
                UpdateAdGroupInput,
                AdGroupMutationResult,
                "updateAdGroup-success",
            ),
            (
                DeleteAdGroupFlow(connection),
                DeleteAdGroupInput,
                AdGroupMutationResult,
                "deleteAdGroup-success",
            ),
            (GetCampaignFlow(connection), GetCampaignInput, CampaignSummary, "getCampaign-found"),
            (create_campaign, CreateCampaignInput, CampaignMutationResult, "createCampaign-created"),
            (
                UpdateCampaignFlow(connection),
                UpdateCampaignInput,
                CampaignMutationResult,
                "updateCampaign-updated",
            ),
            (
                DeleteCampaignFlow(connection),
                DeleteCampaignInput,
                CampaignMutationResult,
                "deleteCampaign-deleted",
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
            ) as client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, name in flows:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"microsoft-advertising-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    recorder.assert_complete()
                created = scenarios["createCampaign-created"]
                unavailable = scenarios["createCampaign-503"]["exchanges"][0]
                case = {
                    **created,
                    "exchanges": [unavailable, *created["exchanges"]],
                    "expected": {**created["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                request = codecs.resolve(CreateCampaignInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"microsoft-advertising-retry-{uuid4().hex}"
                await client.start_flow(create_campaign, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                recorder.assert_complete()

                ambiguous = scenarios["createCampaign-500"]["exchanges"][0]
                uncertain = scenarios["createCampaign-uncertain"]
                case = {
                    **uncertain,
                    "exchanges": [ambiguous] * 3,
                    "expected": {**uncertain["expected"], "requestCount": 3},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                flow_id = f"microsoft-advertising-create-uncertain-{uuid4().hex}"
                await client.start_flow(create_campaign, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                recorder.assert_complete()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
