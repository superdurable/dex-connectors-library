# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Odoo management operations through a real Dex Worker."""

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

from dex_connectors.odoo import (
    Client,
    Config,
    Contact,
    ContactsPage,
    CreateContactInput,
    CreatedContact,
    CreatedOpportunity,
    CreatedRecord,
    CreateOpportunityInput,
    CreateRecordInput,
    Credentials,
    DeleteContactInput,
    DeletedContact,
    DeletedOpportunity,
    DeletedRecord,
    DeleteOpportunityInput,
    DeleteRecordInput,
    GetContactInput,
    GetOpportunityInput,
    GetRecordInput,
    ListContactsInput,
    ListOpportunitiesInput,
    ListRecordsInput,
    OpportunitiesPage,
    Opportunity,
    Record,
    RecordsPage,
    UpdateContactInput,
    UpdatedContact,
    UpdatedOpportunity,
    UpdatedRecord,
    UpdateOpportunityInput,
    UpdateRecordInput,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CreateContactFlow,
    CreateOpportunityFlow,
    CreateRecordFlow,
    DeleteContactFlow,
    DeleteOpportunityFlow,
    DeleteRecordFlow,
    GetContactFlow,
    GetOpportunityFlow,
    GetRecordFlow,
    ListContactsFlow,
    ListOpportunitiesFlow,
    ListRecordsFlow,
    UpdateContactFlow,
    UpdateOpportunityFlow,
    UpdateRecordFlow,
)

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_odoo_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Odoo creation through Dex."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/odoo/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("odoo", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-odoo-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(
                base_url="http://127.0.0.1:8848",
                database="mycompany",
            ),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create_contact = CreateContactFlow(connection)
        create_record = CreateRecordFlow(connection)
        get_record = GetRecordFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListContactsFlow(connection), ListContactsInput, ContactsPage, "listContacts-success"),
            (GetContactFlow(connection), GetContactInput, Contact, "getContact-success"),
            (create_contact, CreateContactInput, CreatedContact, "createContact-success"),
            (UpdateContactFlow(connection), UpdateContactInput, UpdatedContact, "updateContact-success"),
            (DeleteContactFlow(connection), DeleteContactInput, DeletedContact, "deleteContact-success"),
            (
                ListOpportunitiesFlow(connection),
                ListOpportunitiesInput,
                OpportunitiesPage,
                "listOpportunities-success",
            ),
            (GetOpportunityFlow(connection), GetOpportunityInput, Opportunity, "getOpportunity-success"),
            (
                CreateOpportunityFlow(connection),
                CreateOpportunityInput,
                CreatedOpportunity,
                "createOpportunity-success",
            ),
            (
                UpdateOpportunityFlow(connection),
                UpdateOpportunityInput,
                UpdatedOpportunity,
                "updateOpportunity-success",
            ),
            (
                DeleteOpportunityFlow(connection),
                DeleteOpportunityInput,
                DeletedOpportunity,
                "deleteOpportunity-success",
            ),
            (ListRecordsFlow(connection), ListRecordsInput, RecordsPage, "listRecords-success"),
            (get_record, GetRecordInput, Record, "getRecord-success"),
            (create_record, CreateRecordInput, CreatedRecord, "createRecord-success"),
            (UpdateRecordFlow(connection), UpdateRecordInput, UpdatedRecord, "updateRecord-success"),
            (DeleteRecordFlow(connection), DeleteRecordInput, DeletedRecord, "deleteRecord-success"),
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
                exact_flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
                    (get_record, GetRecordInput, Record, "getRecord-nested-json-int64"),
                    (create_record, CreateRecordInput, CreatedRecord, "createRecord-nested-json-int64"),
                ]
                for flow, input_type, output_type, name in [*flows, *exact_flows]:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"odoo-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    recorder.assert_complete()
                record = scenarios["createRecord-success"]
                retry = scenarios["createRecord-unavailable"]["exchanges"][0]
                case = {
                    **record,
                    "exchanges": [retry, *record["exchanges"]],
                    "expected": {**record["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                request = codecs.resolve(CreateRecordInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"odoo-create-retry-{uuid4().hex}"
                await client.start_flow(create_record, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                recorder.assert_complete()

                duplicate = scenarios["createContact-rejected"]
                failure = scenarios["createContact-unknown-409"]["exchanges"][0]
                case = {
                    **duplicate,
                    "exchanges": [failure, *duplicate["exchanges"], *duplicate["exchanges"]],
                    "expected": {**duplicate["expected"], "requestCount": 3},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                request = codecs.resolve(CreateContactInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"odoo-create-uncertain-{uuid4().hex}"
                await client.start_flow(create_contact, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                recorder.assert_complete()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
