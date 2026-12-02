# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run ZendeskSupport management operations through a real Dex Worker."""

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

from dex_connectors.creatio import (
    AccountsPage,
    AccountSummary,
    AccountWriteOutput,
    ActivitiesPage,
    ActivitySummary,
    ActivityWriteOutput,
    Client,
    Config,
    ContactsPage,
    ContactSummary,
    ContactWriteOutput,
    CreateAccountInput,
    CreateActivityInput,
    CreateContactInput,
    CreateLeadInput,
    CreateOpportunityInput,
    Credentials,
    DeleteAccountInput,
    DeleteActivityInput,
    DeleteContactInput,
    DeleteLeadInput,
    DeleteOpportunityInput,
    GetAccountInput,
    GetActivityInput,
    GetLeadInput,
    GetOpportunityInput,
    LeadsPage,
    LeadSummary,
    LeadWriteOutput,
    ListAccountsInput,
    ListActivitiesInput,
    ListContactsInput,
    ListLeadsInput,
    ListOpportunitiesInput,
    OpportunitiesPage,
    OpportunitySummary,
    OpportunityWriteOutput,
    UpdateAccountInput,
    UpdateActivityInput,
    UpdateContactInput,
    UpdateLeadInput,
    UpdateOpportunityInput,
    new_connection,
)

from . import operations
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_creatio_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Creatio creation through Dex."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/creatio/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("creatio", CONNECTION_NAME)
    credentials = Credentials(
        "sample-client-id", SecretString("sample-client-secret"), SecretString("sample-access-token")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848", token_endpoint="http://127.0.0.1:8848/connect/token"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        create_contact = operations.CreateContactFlow(connection)
        create_activity = operations.CreateActivityFlow(connection)
        update_contact = operations.UpdateContactFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (operations.GetLeadFlow(connection), GetLeadInput, LeadSummary, "getLead-found"),
            (operations.ListLeadsFlow(connection), ListLeadsInput, LeadsPage, "listLeads-success"),
            (operations.CreateLeadFlow(connection), CreateLeadInput, LeadSummary, "createLead-success"),
            (operations.UpdateLeadFlow(connection), UpdateLeadInput, LeadWriteOutput, "updateLead-success"),
            (operations.DeleteLeadFlow(connection), DeleteLeadInput, LeadWriteOutput, "deleteLead-success"),
            (operations.GetAccountFlow(connection), GetAccountInput, AccountSummary, "getAccount-found"),
            (
                operations.ListAccountsFlow(connection),
                ListAccountsInput,
                AccountsPage,
                "listAccounts-success",
            ),
            (
                operations.CreateAccountFlow(connection),
                CreateAccountInput,
                AccountSummary,
                "createAccount-success",
            ),
            (
                operations.UpdateAccountFlow(connection),
                UpdateAccountInput,
                AccountWriteOutput,
                "updateAccount-success",
            ),
            (
                operations.DeleteAccountFlow(connection),
                DeleteAccountInput,
                AccountWriteOutput,
                "deleteAccount-success",
            ),
            (
                operations.GetOpportunityFlow(connection),
                GetOpportunityInput,
                OpportunitySummary,
                "getOpportunity-found",
            ),
            (
                operations.ListOpportunitiesFlow(connection),
                ListOpportunitiesInput,
                OpportunitiesPage,
                "listOpportunities-success",
            ),
            (
                operations.CreateOpportunityFlow(connection),
                CreateOpportunityInput,
                OpportunitySummary,
                "createOpportunity-success",
            ),
            (
                operations.UpdateOpportunityFlow(connection),
                UpdateOpportunityInput,
                OpportunityWriteOutput,
                "updateOpportunity-success",
            ),
            (
                operations.DeleteOpportunityFlow(connection),
                DeleteOpportunityInput,
                OpportunityWriteOutput,
                "deleteOpportunity-success",
            ),
            (operations.GetActivityFlow(connection), GetActivityInput, ActivitySummary, "getActivity-found"),
            (
                operations.ListActivitiesFlow(connection),
                ListActivitiesInput,
                ActivitiesPage,
                "listActivities-success",
            ),
            (create_activity, CreateActivityInput, ActivitySummary, "createActivity-success"),
            (
                operations.UpdateActivityFlow(connection),
                UpdateActivityInput,
                ActivityWriteOutput,
                "updateActivity-success",
            ),
            (
                operations.DeleteActivityFlow(connection),
                DeleteActivityInput,
                ActivityWriteOutput,
                "deleteActivity-success",
            ),
            (
                operations.ListContactsFlow(connection),
                ListContactsInput,
                ContactsPage,
                "listContacts-success",
            ),
            (create_contact, CreateContactInput, ContactSummary, "createContact-success"),
            (update_contact, UpdateContactInput, ContactWriteOutput, "updateContact-success"),
            (
                operations.DeleteContactFlow(connection),
                DeleteContactInput,
                ContactWriteOutput,
                "deleteContact-success",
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
                additional: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
                    (
                        create_activity,
                        CreateActivityInput,
                        ActivitySummary,
                        "createActivity-nanosecond-range",
                    ),
                    (update_contact, UpdateContactInput, ContactWriteOutput, "updateContact-clear-email"),
                ]
                for flow, input_type, output_type, name in [*flows, *additional]:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"creatio-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                created = scenarios["createContact-success"]
                unavailable = scenarios["createContact-serverUnavailable"]["exchanges"][0]
                case = {
                    **created,
                    "exchanges": [unavailable, *created["exchanges"]],
                    "expected": {**created["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                request = codecs.resolve(CreateContactInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"creatio-create-retry-{uuid4().hex}"
                await client.start_flow(create_contact, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message

                case = scenarios["createContact-send-cap-from-first-attempt"]
                recorder = ExchangeRecorder(case, case["callId"], "")
                flow_id = f"creatio-create-uncertain-{uuid4().hex}"
                await client.start_flow(create_contact, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
