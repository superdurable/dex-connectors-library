# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Marketo management operations through a real Dex Worker."""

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

from dex_connectors.adobe_marketo import (
    ActivityPage,
    ActivityPagingToken,
    ActivityTypes,
    Client,
    CompanyProfile,
    CompanyWriteResult,
    Config,
    CreateCompanyInput,
    CreatedLead,
    CreateLeadInput,
    CreateOpportunityInput,
    Credentials,
    DeleteCompanyInput,
    DeletedCompany,
    DeletedOpportunity,
    DeleteOpportunityInput,
    FindLeadsByEmailInput,
    GetActivityPagingTokenInput,
    GetCompanyByExternalIDInput,
    GetOpportunityByExternalIDInput,
    LeadProfilesPage,
    ListActivitiesInput,
    ListActivityTypesInput,
    OpportunityProfile,
    OpportunityWriteResult,
    SyncedLead,
    UpdatedLead,
    UpdateLeadInput,
    UpsertCompanyInput,
    UpsertLeadByEmailInput,
    UpsertOpportunityInput,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CreateCompanyFlow,
    CreateLeadFlow,
    CreateOpportunityFlow,
    DeleteCompanyFlow,
    DeleteOpportunityFlow,
    FindLeadsByEmailFlow,
    GetActivityPagingTokenFlow,
    GetCompanyByExternalIDFlow,
    GetOpportunityByExternalIDFlow,
    ListActivitiesFlow,
    ListActivityTypesFlow,
    UpdateLeadFlow,
    UpsertCompanyFlow,
    UpsertLeadByEmailFlow,
    UpsertOpportunityFlow,
)

ROOT = Path(__file__).parents[6]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_marketo_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Marketo creation through Dex."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/adobe/marketo/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("adobe", CONNECTION_NAME)
    credentials = Credentials(
        "sample-client-id",
        SecretString("sample-client-secret"),
        SecretString("sample-access-token"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(
                rest_endpoint="https://123-ABC-456.mktorest.com/rest",
                token_endpoint="https://123-ABC-456.mktorest.com/identity/oauth/token",
            ),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create_lead = CreateLeadFlow(connection)
        create_company = CreateCompanyFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                GetOpportunityByExternalIDFlow(connection),
                GetOpportunityByExternalIDInput,
                OpportunityProfile,
                "getOpportunityByExternalID-found",
            ),
            (
                CreateOpportunityFlow(connection),
                CreateOpportunityInput,
                OpportunityWriteResult,
                "createOpportunity-created",
            ),
            (
                UpsertOpportunityFlow(connection),
                UpsertOpportunityInput,
                OpportunityWriteResult,
                "upsertOpportunity-synced",
            ),
            (
                DeleteOpportunityFlow(connection),
                DeleteOpportunityInput,
                DeletedOpportunity,
                "deleteOpportunity-deleted",
            ),
            (
                GetCompanyByExternalIDFlow(connection),
                GetCompanyByExternalIDInput,
                CompanyProfile,
                "getCompanyByExternalID-found",
            ),
            (create_company, CreateCompanyInput, CompanyWriteResult, "createCompany-created"),
            (UpsertCompanyFlow(connection), UpsertCompanyInput, CompanyWriteResult, "upsertCompany-synced"),
            (DeleteCompanyFlow(connection), DeleteCompanyInput, DeletedCompany, "deleteCompany-deleted"),
            (
                GetActivityPagingTokenFlow(connection),
                GetActivityPagingTokenInput,
                ActivityPagingToken,
                "getActivityPagingToken-found",
            ),
            (
                ListActivityTypesFlow(connection),
                ListActivityTypesInput,
                ActivityTypes,
                "listActivityTypes-found",
            ),
            (ListActivitiesFlow(connection), ListActivitiesInput, ActivityPage, "listActivities-found"),
            (create_lead, CreateLeadInput, CreatedLead, "createLead-success"),
            (
                UpsertLeadByEmailFlow(connection),
                UpsertLeadByEmailInput,
                SyncedLead,
                "upsertLeadByEmail-success",
            ),
            (
                FindLeadsByEmailFlow(connection),
                FindLeadsByEmailInput,
                LeadProfilesPage,
                "findLeadsByEmail-success",
            ),
            (UpdateLeadFlow(connection), UpdateLeadInput, UpdatedLead, "updateLead-success"),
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
                    recorder = ExchangeRecorder(case, case["callId"], "/rest")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"marketo-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    recorder.assert_complete()
                company = scenarios["createCompany-created"]
                retry = scenarios["createCompany-unavailable"]["exchanges"][0]
                case = {
                    **company,
                    "exchanges": [retry, *company["exchanges"]],
                    "expected": {**company["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "/rest")
                request = codecs.resolve(CreateCompanyInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"marketo-create-retry-{uuid4().hex}"
                await client.start_flow(create_company, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                recorder.assert_complete()

                duplicate = scenarios["createLead-already-exists"]
                failure = scenarios["createLead-retry-500"]["exchanges"][0]
                case = {
                    **duplicate,
                    "exchanges": [failure, *duplicate["exchanges"], *duplicate["exchanges"]],
                    "expected": {**duplicate["expected"], "requestCount": 3},
                }
                recorder = ExchangeRecorder(case, case["callId"], "/rest")
                request = codecs.resolve(CreateLeadInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"marketo-create-uncertain-{uuid4().hex}"
                await client.start_flow(create_lead, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                recorder.assert_complete()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
