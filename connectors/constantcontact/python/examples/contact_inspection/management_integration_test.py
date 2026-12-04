# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Constant Contact management operations through a real Dex Worker."""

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

from dex_connectors.constantcontact import (
    ActivitiesPage,
    ActivityMetadata,
    Client,
    Config,
    ContactListMetadata,
    ContactListsPage,
    ContactMetadata,
    ContactsPage,
    CreateContactInput,
    CreateContactListInput,
    CreateSegmentInput,
    Credentials,
    DeleteContactInput,
    DeleteContactListInput,
    DeleteContactListOutput,
    DeleteContactOutput,
    DeleteSegmentInput,
    DeleteSegmentOutput,
    GetActivityInput,
    GetContactListInput,
    GetSegmentInput,
    ListActivitiesInput,
    ListContactListsInput,
    ListContactsInput,
    ListSegmentsInput,
    SegmentMetadata,
    SegmentsPage,
    UpdateContactInput,
    UpdateContactListInput,
    UpdateSegmentInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateContactFlow,
    CreateContactListFlow,
    CreateSegmentFlow,
    DeleteContactFlow,
    DeleteContactListFlow,
    DeleteSegmentFlow,
    GetActivityFlow,
    GetContactListFlow,
    GetSegmentFlow,
    ListActivitiesFlow,
    ListContactListsFlow,
    ListContactsFlow,
    ListSegmentsFlow,
    UpdateContactFlow,
    UpdateContactListFlow,
    UpdateSegmentFlow,
)


@pytest.mark.asyncio
async def test_constant_contact_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded contact creation through Dex."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/constantcontact/scenarios.json"
    scenarios = {case["name"]: case for case in json.loads(fixture_path.read_text())["scenarios"]}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == "/v3" + exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        assert (json.loads(request.content) if request.content else None) == exchange.get("requestBody")
        for name, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(name) == values
        return httpx.Response(
            exchange["status"], headers=exchange["headers"], content=exchange["body"].encode()
        )

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("constantcontact", CONNECTION_NAME)
    credentials = Credentials(
        "app-id",
        SecretString("app-secret"),
        SecretString("sample-access-token"),
        SecretString("sample-refresh-token"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v3"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create = CreateContactFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (GetSegmentFlow(connection), GetSegmentInput, SegmentMetadata, "getSegment-success"),
            (ListSegmentsFlow(connection), ListSegmentsInput, SegmentsPage, "listSegments-success"),
            (CreateSegmentFlow(connection), CreateSegmentInput, SegmentMetadata, "createSegment-success"),
            (UpdateSegmentFlow(connection), UpdateSegmentInput, SegmentMetadata, "updateSegment-success"),
            (DeleteSegmentFlow(connection), DeleteSegmentInput, DeleteSegmentOutput, "deleteSegment-success"),
            (GetActivityFlow(connection), GetActivityInput, ActivityMetadata, "getActivity-success"),
            (ListActivitiesFlow(connection), ListActivitiesInput, ActivitiesPage, "listActivities-success"),
            (create, CreateContactInput, ContactMetadata, "createContact-success"),
            (ListContactsFlow(connection), ListContactsInput, ContactsPage, "listContacts-success"),
            (UpdateContactFlow(connection), UpdateContactInput, ContactMetadata, "updateContact-success"),
            (DeleteContactFlow(connection), DeleteContactInput, DeleteContactOutput, "deleteContact-success"),
            (
                GetContactListFlow(connection),
                GetContactListInput,
                ContactListMetadata,
                "getContactList-success",
            ),
            (
                ListContactListsFlow(connection),
                ListContactListsInput,
                ContactListsPage,
                "listContactLists-success",
            ),
            (
                CreateContactListFlow(connection),
                CreateContactListInput,
                ContactListMetadata,
                "createContactList-success",
            ),
            (
                UpdateContactListFlow(connection),
                UpdateContactListInput,
                ContactListMetadata,
                "updateContactList-success",
            ),
            (
                DeleteContactListFlow(connection),
                DeleteContactListInput,
                DeleteContactListOutput,
                "deleteContactList-success",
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
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"cc-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
                success = scenarios["createContact-success"]
                request = codecs.resolve(CreateContactInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(success["input"]))
                )
                pending.extend(scenarios["createContact-serviceUnavailable"]["exchanges"])
                pending.extend(success["exchanges"])
                flow_id = f"cc-create-retry-{uuid4().hex}"
                await client.start_flow(create, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert not pending

                failure = scenarios["createContact-serverFailure"]["exchanges"][0]
                lookup = scenarios["createContact-readBackThenResend"]["exchanges"][0]
                pending.extend([failure, lookup, failure, lookup, failure, lookup])
                flow_id = f"cc-create-send-cap-{uuid4().hex}"
                await client.start_flow(create, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
