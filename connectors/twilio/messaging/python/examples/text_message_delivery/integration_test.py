# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the checked-in Twilio Flow through a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.twilio_messaging import (
    Client,
    Config,
    Credentials,
    DeletedMessage,
    ListMessagesInput,
    Message,
    MessagePage,
    RedactMessageInput,
    SendMessageInput,
    new_connection,
)

from .flow import CONNECTION_NAME, MessageDeliveryFlow
from .maintenance import MessageListFlow, MessageMaintenanceFlow


@pytest.mark.asyncio
async def test_message_delivery_real_dex(tmp_path: Path) -> None:
    """Cover send, read, and an unwired uncertain outcome through Dex persistence."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    account = "AC" + "0123456789abcdef" * 2
    sid = "SM" + "fedcba9876543210" * 2
    requests: list[httpx.Request] = []
    redaction_attempts = 0
    deletion_attempts = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal redaction_attempts, deletion_attempts
        requests.append(request)
        resource = {
            "sid": sid,
            "account_sid": account,
            "from": "+14155550100",
            "to": "+14155550123",
            "status": "queued",
            "direction": "outbound-api",
            "num_segments": "1",
            "num_media": "0",
            "date_created": "Wed, 30 Sep 2026 17:04:05 +0000",
            "body": "private fixture body",
        }
        if request.method == "GET" and request.url.path.endswith("/Messages.json"):
            return httpx.Response(200, json={"messages": [resource], "page": 0, "page_size": 3})
        if request.method == "DELETE":
            deletion_attempts += 1
            return httpx.Response(404, json={} if deletion_attempts == 1 else {"code": 20404})
        if request.method == "POST" and request.url.path.endswith(f"/{sid}.json"):
            assert request.content == b"Body="
            redaction_attempts += 1
            if redaction_attempts == 1:
                return httpx.Response(200, json={**resource, "sid": "SM" + "0" * 32})
            return httpx.Response(200, json=resource)
        if request.method == "POST" and b"uncertain" in request.content:
            return httpx.Response(500, json={})
        return httpx.Response(201 if request.method == "POST" else 200, json=resource)

    reference = ConnectionRef("twilio", CONNECTION_NAME)
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as provider_http_client:
        client = Client(
            Config(
                account_sid=account,
                default_sender="+14155550100",
                endpoint="http://127.0.0.1:24209/2010-04-01",
            ),
            StaticCredentialProvider({reference: Credentials(auth_token=SecretString("inert-twilio-token"))}),
            provider_http_client,
        )
        connection = new_connection(client, reference)
        flow = MessageDeliveryFlow(connection)
        listing = MessageListFlow(connection)
        maintenance = MessageMaintenanceFlow(connection)
        registry = dex.Registry([flow, listing, maintenance], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as dex_client:
                flow_id = f"twilio-python-delivery-{uuid4().hex}"
                await dex_client.start_flow(
                    flow, flow_id, SendMessageInput(to="+14155550123", body="Your table is ready.")
                )
                completed = await dex_client.wait_for_flow(flow_id, timedelta(seconds=30))
                assert completed.status == dex.FlowStatus.COMPLETED, completed.error_message
                message = completed.single_output(Message)
                assert message.sid == sid
                assert message.status == "queued"
                assert [request.method for request in requests] == ["POST", "GET"]

                uncertain_id = f"twilio-python-uncertain-{uuid4().hex}"
                await dex_client.start_flow(
                    flow, uncertain_id, SendMessageInput(to="+14155550123", body="uncertain")
                )
                failed = await dex_client.wait_for_flow(uncertain_id, timedelta(seconds=30))
                assert failed.status == dex.FlowStatus.FAILED
                assert failed.error_message and "uncertain" in failed.error_message
                assert [request.method for request in requests[2:]] == ["POST", "POST", "POST"]

                list_id = f"twilio-python-list-{uuid4().hex}"
                await dex_client.start_flow(
                    listing, list_id, ListMessagesInput(to="+14155550123", page_size=3)
                )
                listed = await dex_client.wait_for_flow(list_id, timedelta(seconds=30))
                assert listed.status == dex.FlowStatus.COMPLETED, listed.error_message
                page = listed.single_output(MessagePage)
                assert len(page.messages) == 1 and page.messages[0].sid == sid
                assert not hasattr(page.messages[0], "body")
                assert requests[-1].url.params["To"] == "+14155550123"
                assert requests[-1].url.params["PageSize"] == "3"

                maintenance_start = len(requests)
                maintenance_id = f"twilio-python-maintenance-{uuid4().hex}"
                await dex_client.start_flow(maintenance, maintenance_id, RedactMessageInput(sid))
                deleted = await dex_client.wait_for_flow(maintenance_id, timedelta(seconds=30))
                assert deleted.status == dex.FlowStatus.COMPLETED, deleted.error_message
                assert deleted.single_output(DeletedMessage).message_sid == sid
                assert [request.method for request in requests[maintenance_start:]] == [
                    "POST",
                    "POST",
                    "DELETE",
                    "DELETE",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
