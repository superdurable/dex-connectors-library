# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify the Mailgun send Step through a real Dex Worker."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors import mailgun

from .send_message import EmailRequest, SendMessageFlow


async def test_retry_then_confirmed_send(tmp_path: Path) -> None:
    requests: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request.method + " " + request.url.path)
        if len(requests) == 1:
            return httpx.Response(503, json={})
        return httpx.Response(202, json={"id": "<queued@example.test>"})

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("mailgun", "mailgun")
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
        provider = mailgun.Client(
            mailgun.Config(),
            StaticCredentialProvider({reference: mailgun.Credentials(SecretString("example-key"))}),
            http,
        )
        flow = SendMessageFlow(mailgun.new_connection(provider, reference))
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        serving = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = "mailgun-send-" + str(uuid4())
                await client.start_flow(
                    flow,
                    flow_id,
                    EmailRequest(
                        domain="example.test",
                        sender="sender@example.test",
                        recipient="recipient@example.test",
                        subject="test",
                        text="hello",
                    ),
                )
                result = await client.wait_for_flow(flow_id, timedelta(seconds=50))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(mailgun.SentMessage) == mailgun.SentMessage(
                    "<queued@example.test>"
                )
                assert requests == ["POST /v3/example.test/messages"] * 2
        finally:
            await worker.stop()
            await serving
            cache.close()
