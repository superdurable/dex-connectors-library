# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the runnable mailbox Flows across a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from typing import TypeVar
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.google_gmail import (
    Config,
    Credentials,
    GetLabelInput,
    GetThreadInput,
    GmailProvider,
    Label,
    LabelsList,
    ListLabelsInput,
    ListMessagesInput,
    ListThreadsInput,
    MessageIdentity,
    MessagesPage,
    Thread,
    ThreadsPage,
    new_connection,
)
from examples.mailbox import (
    CONNECTION_NAME,
    MailboxLabelListFlow,
    MailboxLabelReadFlow,
    MailboxMessageSearchFlow,
    MailboxThreadReadFlow,
    MailboxThreadSearchFlow,
)

Input = TypeVar("Input")


async def _run(client: dex.AsyncClient, flow: dex.Flow[Input], input: Input) -> dex.FlowResult:
    flow_id = f"gmail-mailbox-python-{uuid4().hex}"
    await client.start_flow(flow, flow_id, input)
    result = await client.wait_for_flow(flow_id, timeout=timedelta(seconds=25))
    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
    return result


@pytest.mark.asyncio
async def test_mailbox_queries_through_real_dex(tmp_path: Path) -> None:
    """Check authenticated pagination, decoded messages, and labels with a simulated Gmail API."""
    requests: list[str] = []
    label = {"id": "INBOX", "name": "Inbox", "type": "system", "messagesUnread": 2}
    thread = {
        "id": "thread-1",
        "snippet": "One message",
        "messages": [
            {
                "id": "message-1",
                "threadId": "thread-1",
                "internalDate": "1000",
                "payload": {"mimeType": "text/plain", "body": {"data": "aGVsbG8"}},
            }
        ],
    }

    def reply(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.headers["Authorization"] == "Bearer synthetic-token"
        path = request.url.path.removeprefix("/gmail/v1/users/me")
        requests.append(path)
        if path == "/messages":
            assert request.url.params.get_list("labelIds") == ["INBOX", "UNREAD"]
            assert request.url.params["q"] == "is:unread"
            if requests.count(path) == 1:
                return httpx.Response(429, headers={"Retry-After": "0"})
            return httpx.Response(
                200,
                json={
                    "messages": [{"id": "message-1", "threadId": "thread-1"}],
                    "nextPageToken": "next==",
                },
            )
        if path == "/threads":
            return httpx.Response(200, json={"threads": [{"id": "thread-1", "snippet": "One message"}]})
        if path == "/threads/thread-1":
            assert request.url.params["format"] == "full"
            return httpx.Response(200, json=thread)
        if path == "/labels":
            return httpx.Response(200, json={"labels": [label]})
        assert path == "/labels/INBOX"
        return httpx.Response(200, json=label)

    reference = ConnectionRef("google", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(SecretString("synthetic-token"), "owner@example.com")}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(reply)) as http_client:
        provider = GmailProvider(
            Config(endpoint="http://127.0.0.1:12345/gmail/v1"), credentials, http_client=http_client
        )
        connection = new_connection(provider, reference)
        messages = MailboxMessageSearchFlow(connection)
        threads = MailboxThreadSearchFlow(connection)
        one_thread = MailboxThreadReadFlow(connection)
        all_labels = MailboxLabelListFlow(connection)
        one_label = MailboxLabelReadFlow(connection)
        registry = dex.Registry(
            [messages, threads, one_thread, all_labels, one_label], allow_async_handlers=True
        )
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                page = await _run(
                    client, messages, ListMessagesInput(query="is:unread", label_ids=("INBOX", "UNREAD"))
                )
                assert page.single_output(MessagesPage) == MessagesPage(
                    (MessageIdentity("message-1", "thread-1"),), "next=="
                )
                thread_page = await _run(client, threads, ListThreadsInput())
                assert thread_page.single_output(ThreadsPage).threads[0].id == "thread-1"
                decoded = await _run(client, one_thread, GetThreadInput("thread-1"))
                assert decoded.single_output(Thread).messages[0].text_body == "hello"
                listed = await _run(client, all_labels, ListLabelsInput())
                assert listed.single_output(LabelsList).labels == (
                    Label("INBOX", "Inbox", "system", messages_unread=2),
                )
                found = await _run(client, one_label, GetLabelInput("INBOX"))
                assert found.single_output(Label).messages_unread == 2
                assert requests == [
                    "/messages",
                    "/messages",
                    "/threads",
                    "/threads/thread-1",
                    "/labels",
                    "/labels/INBOX",
                ]
        finally:
            await worker.close()
            await worker_task
            cache.close()
            await connection.aclose()
