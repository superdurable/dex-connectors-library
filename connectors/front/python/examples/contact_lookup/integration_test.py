# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the Front example through a real Dex Worker and Client."""

import asyncio
import json
import os
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.front import (
    Client,
    CommentsPage,
    Config,
    Contact,
    ContactsPage,
    Credentials,
    DirectoryPage,
    FindContactByEmailOutput,
    GetContactInput,
    GetMessageInput,
    ListContactsInput,
    ListConversationCommentsInput,
    ListConversationMessagesInput,
    ListInboxesInput,
    ListTagsInput,
    ListTeammatesInput,
    Message,
    MessagesPage,
    SendNewMessageInput,
    SentMessage,
    new_connection,
)

from .flow import CONNECTION_NAME, ContactLookupFlow, ContactLookupRequest


@pytest.mark.asyncio
async def test_contact_lookup_retries_and_fails_unwired_not_found(tmp_path: Path) -> None:
    """Verify durable retry and optional branch routing against a local provider."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[str] = []

    class FrontHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            requests.append(self.path)
            if "missing" in self.path:
                self.send_response(404)
                self.end_headers()
                return
            if len(requests) == 1:
                self.send_response(429)
                self.end_headers()
                return
            body = (
                b'{"id":"crd_100","name":"Jane","handles":'
                b'[{"handle":"jane@acme.example.com","source":"email"}]}'
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            pass  # The stand-in logs no request details or credentials.

    provider = ThreadingHTTPServer(("127.0.0.1", 0), FrontHandler)
    provider_thread = Thread(target=provider.serve_forever, daemon=True)
    provider_thread.start()
    reference = ConnectionRef("front", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("front-inert-test-token"))})
    client = Client(Config(), credentials, api_base_url=f"http://127.0.0.1:{provider.server_port}")
    connection = new_connection(client, reference)
    flow = ContactLookupFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=30)
        async with dex.AsyncClient(
            registry, cache, dex.ClientOptions(server_address=server_address)
        ) as dex_client:
            success_id = f"front-python-found-{uuid4().hex}"
            await dex_client.start_flow(flow, success_id, ContactLookupRequest("jane@acme.example.com"))
            success = await asyncio.wait_for(dex_client.wait_for_flow(success_id, timedelta(seconds=30)), 40)
            assert success.status == dex.FlowStatus.COMPLETED, success.error_message
            output = success.single_output(FindContactByEmailOutput)
            assert output.contacts[0].id == "crd_100"
            assert requests.count("/contacts/alt:email:jane@acme.example.com") == 2

            missing_id = f"front-python-missing-{uuid4().hex}"
            await dex_client.start_flow(flow, missing_id, ContactLookupRequest("missing@acme.example.com"))
            missing = await asyncio.wait_for(dex_client.wait_for_flow(missing_id, timedelta(seconds=30)), 40)
            assert missing.status == dex.FlowStatus.FAILED
            assert missing.error_message is not None and "notFound" in missing.error_message
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await connection.aclose()
        provider.shutdown()
        provider.server_close()
        provider_thread.join(timeout=5)

@pytest.mark.asyncio
async def test_front_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a send retry."""
    from .operations import (
        GetContactFlow,
        GetMessageFlow,
        ListContactsFlow,
        ListConversationCommentsFlow,
        ListConversationMessagesFlow,
        ListInboxesFlow,
        ListTagsFlow,
        ListTeammatesFlow,
        SendNewMessageFlow,
    )

    fixture_path = Path(__file__).parents[5] / "conformance/connectors/front/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "getContact": "getContact-found",
        "listContacts": "listContacts-nextPage",
        "listInboxes": "listInboxes-listed",
        "listTags": "listTags-nextPage",
        "listTeammates": "listTeammates-listed",
        "getMessage": "getMessage-found",
        "listConversationMessages": "listConversationMessages-nextPage",
        "listConversationComments": "listConversationComments-listed",
        "sendNewMessage": "sendNewMessage-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    send_target = ("POST", "/channels/alt:address:support@example.com/messages")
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
        received.append(target)
        if target == send_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("front", CONNECTION_NAME)
    credentials = StaticCredentialProvider({
        reference: Credentials(SecretString("front-unit-test-token-0123456789"))
    })
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(), credentials, http_client, api_base_url="http://127.0.0.1:12345")
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (GetContactFlow(connection), GetContactInput, Contact, "getContact"),
            (ListContactsFlow(connection), ListContactsInput, ContactsPage, "listContacts"),
            (ListInboxesFlow(connection), ListInboxesInput, DirectoryPage, "listInboxes"),
            (ListTagsFlow(connection), ListTagsInput, DirectoryPage, "listTags"),
            (ListTeammatesFlow(connection), ListTeammatesInput, DirectoryPage, "listTeammates"),
            (GetMessageFlow(connection), GetMessageInput, Message, "getMessage"),
            (
                ListConversationMessagesFlow(connection),
                ListConversationMessagesInput,
                MessagesPage,
                "listConversationMessages",
            ),
            (
                ListConversationCommentsFlow(connection),
                ListConversationCommentsInput,
                CommentsPage,
                "listConversationComments",
            ),
            (SendNewMessageFlow(connection), SendNewMessageInput, SentMessage, "sendNewMessage"),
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
                    flow_id = f"front-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, send_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
