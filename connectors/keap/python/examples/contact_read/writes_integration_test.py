# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Keap repeat-safe writes through a real Dex Worker."""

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

from dex_connectors.keap import (
    Client,
    CompanyDeletion,
    CompanyIDInput,
    CompanyProfile,
    Config,
    ContactDeletion,
    ContactNote,
    ContactNoteDeletion,
    ContactNoteIDInput,
    ContactProfile,
    ContactTagChange,
    ContactTagInput,
    Credentials,
    EmailRecordDeletion,
    EmailRecordIDInput,
    FileDeletion,
    FileIDInput,
    GetContactInput,
    OrderDeletion,
    OrderIDInput,
    OrderProfile,
    ProductDeletion,
    ProductIDInput,
    ProductProfile,
    UpdateCompanyInput,
    UpdateContactNoteInput,
    UpdateOrderTitleInput,
    UpdateProductInput,
    UpsertContactInput,
    new_connection,
)

from . import writes
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_keap_safe_write_flows(tmp_path: Path) -> None:
    """Verify every added repeat-safe write through a real Dex Worker."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/keap/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("keap", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-keap-personal-access-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        update_company = writes.UpdateCompanyFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (writes.UpsertContactFlow(connection), UpsertContactInput, ContactProfile, "upsertContact-happy"),
            (writes.DeleteContactFlow(connection), GetContactInput, ContactDeletion, "deleteContact-happy"),
            (update_company, UpdateCompanyInput, CompanyProfile, "updateCompany-happy"),
            (writes.DeleteCompanyFlow(connection), CompanyIDInput, CompanyDeletion, "deleteCompany-happy"),
            (
                writes.UpdateContactNoteFlow(connection),
                UpdateContactNoteInput,
                ContactNote,
                "updateContactNote-happy",
            ),
            (
                writes.DeleteContactNoteFlow(connection),
                ContactNoteIDInput,
                ContactNoteDeletion,
                "deleteContactNote-happy",
            ),
            (
                writes.ApplyContactTagFlow(connection),
                ContactTagInput,
                ContactTagChange,
                "applyContactTag-happy",
            ),
            (
                writes.RemoveContactTagFlow(connection),
                ContactTagInput,
                ContactTagChange,
                "removeContactTag-happy",
            ),
            (
                writes.UpdateOrderTitleFlow(connection),
                UpdateOrderTitleInput,
                OrderProfile,
                "updateOrderTitle-happy",
            ),
            (writes.DeleteOrderFlow(connection), OrderIDInput, OrderDeletion, "deleteOrder-happy"),
            (writes.UpdateProductFlow(connection), UpdateProductInput, ProductProfile, "updateProduct-happy"),
            (writes.DeleteProductFlow(connection), ProductIDInput, ProductDeletion, "deleteProduct-happy"),
            (
                writes.DeleteEmailRecordFlow(connection),
                EmailRecordIDInput,
                EmailRecordDeletion,
                "deleteEmailRecord-happy",
            ),
            (writes.DeleteFileFlow(connection), FileIDInput, FileDeletion, "deleteFile-happy"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.append((update_company, UpdateCompanyInput, CompanyProfile, "updateCompany-staleThenConfirmed"))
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
                    flow_id = f"keap-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
