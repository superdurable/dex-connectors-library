# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the SendGrid resource and tracking Flows."""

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

from dex_connectors.sendgrid import (
    Client,
    Config,
    Contact,
    ContactIDInput,
    ContactJobOutput,
    CreateListInput,
    Credentials,
    DeletedListOutput,
    ListContactsInput,
    ListIDInput,
    ListListsInput,
    ListListsOutput,
    MarketingList,
    SearchContactsInput,
    SearchContactsOutput,
    SendMailInput,
    SendMailOutput,
    UpdateListInput,
    UpsertContactInput,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CreateListFlow,
    DeleteContactFlow,
    DeleteListFlow,
    GetContactFlow,
    GetListFlow,
    ListContactsFlow,
    ListListsFlow,
    SearchContactsFlow,
    SendMailFlow,
    UpdateListFlow,
    UpsertContactFlow,
)


@pytest.mark.asyncio
async def test_sendgrid_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a creation retry."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/sendgrid/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "getContact": "getContact-found",
        "searchContacts": "searchContacts-found",
        "listContacts": "listContacts-limit",
        "upsertContact": "upsertContact-queued",
        "deleteContact": "deleteContact-queued",
        "getList": "getList-found",
        "listLists": "listLists-exact-large-count",
        "updateList": "updateList-updated",
        "deleteList": "deleteList-deleted",
        "createList": "createList-created",
        "sendMail": "sendMail-accepted",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    retry_targets = {("POST", "/v3/marketing/lists"), ("POST", "/v3/mail/send")}
    received: list[tuple[str, str]] = []
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["method"], exchange["path"]] = exchange

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path)
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        assert "Idempotency-Key" not in request.headers
        received.append(target)
        if target in retry_targets and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("sendgrid", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-key-123"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (GetContactFlow(connection), ContactIDInput, Contact, "getContact"),
            (SearchContactsFlow(connection), SearchContactsInput, SearchContactsOutput, "searchContacts"),
            (ListContactsFlow(connection), ListContactsInput, SearchContactsOutput, "listContacts"),
            (UpsertContactFlow(connection), UpsertContactInput, ContactJobOutput, "upsertContact"),
            (DeleteContactFlow(connection), ContactIDInput, ContactJobOutput, "deleteContact"),
            (GetListFlow(connection), ListIDInput, MarketingList, "getList"),
            (ListListsFlow(connection), ListListsInput, ListListsOutput, "listLists"),
            (UpdateListFlow(connection), UpdateListInput, MarketingList, "updateList"),
            (DeleteListFlow(connection), ListIDInput, DeletedListOutput, "deleteList"),
            (CreateListFlow(connection), CreateListInput, MarketingList, "createList"),
            (SendMailFlow(connection), SendMailInput, SendMailOutput, "sendMail"),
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
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"sendgrid-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, *retry_targets])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
