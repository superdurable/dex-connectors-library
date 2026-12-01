# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the PayPal payout Flows with a real Dex Worker and synthetic responses."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.paypal import (
    CancelPayoutItemInput,
    Client,
    Config,
    CreatePayoutBatchInput,
    Credentials,
    GetPayoutBatchInput,
    GetPayoutItemInput,
    PayoutAmount,
    PayoutBatch,
    PayoutItem,
    PayoutRecipient,
    new_connection,
)

from .management import (
    CONNECTION_NAME,
    CancelPayoutItemFlow,
    CreatePayoutBatchFlow,
    GetPayoutBatchFlow,
    GetPayoutItemFlow,
)


async def test_payout_retry_preserves_sender_batch_id(tmp_path: Path) -> None:
    """Verify one retry and the four payout operations using a loopback provider."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[str] = []
    sender_ids: list[str] = []
    header = {"payout_batch_id": "BATCH101", "batch_status": "PENDING"}
    item = {"payout_item_id": "ITEM101", "transaction_status": "UNCLAIMED", "payout_batch_id": "BATCH101"}

    def answer(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        requests.append(f"{request.method} {path}")
        if path == "/v1/oauth2/token":
            assert request.content == b"grant_type=client_credentials"
            return httpx.Response(
                200, json={"access_token": "short-lived-token", "token_type": "Bearer", "expires_in": 3600}
            )
        assert request.headers["Authorization"] == "Bearer short-lived-token"
        if path == "/v1/payments/payouts":
            payload = json.loads(request.content)
            sender_ids.append(payload["sender_batch_header"]["sender_batch_id"])
            assert payload["items"] == [
                {
                    "recipient_type": "EMAIL",
                    "receiver": "recipient@example.invalid",
                    "amount": {"currency": "USD", "value": "1.00"},
                },
            ]
            return (
                httpx.Response(503)
                if len(sender_ids) == 1
                else httpx.Response(201, json={"batch_header": header})
            )
        if path == "/v1/payments/payouts/BATCH101":
            assert request.url.params["page"] == "2"
            return httpx.Response(200, json={"batch_header": header, "items": [item], "total_pages": 2})
        if path == "/v1/payments/payouts-item/ITEM101":
            return httpx.Response(200, json=item)
        assert request.method == "POST" and path == "/v1/payments/payouts-item/ITEM101/cancel"
        assert not request.content
        return httpx.Response(200, json={**item, "transaction_status": "RETURNED"})

    reference = ConnectionRef("paypal", CONNECTION_NAME)
    credentials = Credentials("client-test", SecretString("secret-test"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as transport:
        connection = new_connection(
            Client(
                Config(base_url="http://127.0.0.1:12345"),
                StaticCredentialProvider({reference: credentials}),
                transport,
            ),
            reference,
        )
        create = CreatePayoutBatchFlow(connection)
        batch = GetPayoutBatchFlow(connection)
        lookup = GetPayoutItemFlow(connection)
        cancel = CancelPayoutItemFlow(connection)
        registry = dex.Registry([create, batch, lookup, cancel], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                create_id = f"paypal-create-python-{uuid4().hex}"
                recipient = PayoutRecipient("EMAIL", "recipient@example.invalid", PayoutAmount("USD", "1.00"))
                await client.start_flow(
                    create, create_id, CreatePayoutBatchInput("Test payout", (recipient,))
                )
                created = await client.wait_for_flow(create_id, timedelta(seconds=25))
                assert created.status == dex.FlowStatus.COMPLETED, created.error_message
                assert created.single_output(PayoutBatch).batch_header.payout_batch_id == "BATCH101"
                assert len(sender_ids) == 2 and sender_ids[0] and sender_ids[0] == sender_ids[1]

                batch_id = f"paypal-batch-python-{uuid4().hex}"
                await client.start_flow(batch, batch_id, GetPayoutBatchInput("BATCH101", 2))
                found_batch = await client.wait_for_flow(batch_id, timedelta(seconds=25))
                assert found_batch.status == dex.FlowStatus.COMPLETED, found_batch.error_message
                assert found_batch.single_output(PayoutBatch).items[0].payout_item_id == "ITEM101"

                item_id = f"paypal-item-python-{uuid4().hex}"
                await client.start_flow(lookup, item_id, GetPayoutItemInput("ITEM101"))
                found_item = await client.wait_for_flow(item_id, timedelta(seconds=25))
                assert found_item.status == dex.FlowStatus.COMPLETED, found_item.error_message
                assert found_item.single_output(PayoutItem).transaction_status == "UNCLAIMED"

                cancel_id = f"paypal-cancel-python-{uuid4().hex}"
                await client.start_flow(cancel, cancel_id, CancelPayoutItemInput("ITEM101"))
                canceled = await client.wait_for_flow(cancel_id, timedelta(seconds=25))
                assert canceled.status == dex.FlowStatus.COMPLETED, canceled.error_message
                assert canceled.single_output(PayoutItem).transaction_status == "RETURNED"
                assert requests == [
                    "POST /v1/oauth2/token",
                    "POST /v1/payments/payouts",
                    "POST /v1/payments/payouts",
                    "GET /v1/payments/payouts/BATCH101",
                    "GET /v1/payments/payouts-item/ITEM101",
                    "POST /v1/payments/payouts-item/ITEM101/cancel",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
