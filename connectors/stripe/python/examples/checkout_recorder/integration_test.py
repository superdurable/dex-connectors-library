# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Deliver signed Stripe webhooks through the example receiver to a real Dex Worker and Flow."""

import asyncio
import hashlib
import hmac
import json
import os
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import TriggerContext, TriggerDeliveryAbortedError, TriggerEvent
from dex_connectors.sdk.projectconfig import TriggerInboxKey, load_from_environment

from dex_connectors.stripe import (
    CheckoutSessionEvent,
    ProjectCheckoutSessionUpdatedTriggerRoute,
    new_project_checkout_session_updated_endpoint_runner,
)

from .app import CheckoutRecorderApplication, open_checkout_receiver
from .flow import BINDING_NAME, CONNECTION_NAME, CheckoutRecord, CheckoutRecorderFlow

# Split so that secret scanners do not mistake the inert test values for credentials.
SIGNING_KEY = "integration-" + "signing-key"
API_KEY = "inert-" + "access-token"
INBOX_KEY = TriggerInboxKey("stripe", CONNECTION_NAME, "checkoutSessionUpdated", BINDING_NAME)


def write_project(directory: Path) -> Path:
    """Write the owner-only connections.json that Dex Web saves for the connection and binding."""
    path = directory / "connections.json"
    connection = {
        "connectorId": "stripe",
        "connectionName": CONNECTION_NAME,
        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/stripe/go",
        "provider": "stripe",
        "authMethodId": "api-key-with-webhook",
        "configuration": {},
        "credentials": {"secret_key": API_KEY, "webhook_secret": SIGNING_KEY},
    }
    binding = {
        "connectorId": "stripe",
        "connectionName": CONNECTION_NAME,
        "triggerName": "checkoutSessionUpdated",
        "bindingName": BINDING_NAME,
        "configuration": {"eventTypes": ["checkout.session.completed"]},
    }
    path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [connection],
                "triggerBindings": [binding],
            }
        )
    )
    path.chmod(0o600)
    return path


def checkout_webhook(event_id: str, event_type: str = "checkout.session.completed") -> bytes:
    return json.dumps(
        {
            "object": "event",
            "id": event_id,
            "created": int(time.time()),
            "type": event_type,
            "data": {
                "object": {
                    "object": "checkout.session",
                    "id": "cs_fixture",
                    "payment_status": "paid",
                    "customer_details": {"email": "discarded@example.invalid"},
                }
            },
        }
    ).encode()


async def post_signed(application: object, body: bytes, key: str = SIGNING_KEY) -> int:
    """Post one webhook through the ASGI application, signed as Stripe signs it."""
    timestamp = str(int(time.time()))
    digest = hmac.new(key.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    transport = httpx.ASGITransport(app=application)  # type: ignore[arg-type]
    async with httpx.AsyncClient(transport=transport, base_url="http://recorder") as http_client:
        response = await http_client.post(
            "/webhooks/stripe",
            content=body,
            headers={"Stripe-Signature": f"t={timestamp},v1={digest}"},
        )
    return response.status_code


async def until_answered(application: object, body: bytes) -> int:
    """Retry like Stripe while the binding is still starting (503)."""
    for _ in range(1000):
        status = await post_signed(application, body)
        if status != 503:
            return status
        await asyncio.sleep(0.01)
    raise AssertionError("receiver did not start")


@asynccontextmanager
async def running(receiver: object) -> AsyncIterator[None]:
    """Run the receiver's binding until the block ends, as an ASGI lifespan does."""
    context = TriggerContext()
    task = asyncio.create_task(receiver.run(context))  # type: ignore[attr-defined]
    try:
        yield
    finally:
        context.cancellation.cancel()
        with pytest.raises(TriggerDeliveryAbortedError):
            await task


async def wait_for_checkout_flow(dex_client: dex.AsyncClient, flow_id: str) -> dex.FlowResult:
    """Wait for the Flow the receiver starts asynchronously to exist and complete."""
    for _ in range(1000):
        try:
            result = await asyncio.wait_for(dex_client.wait_for_flow(flow_id, timedelta(seconds=20)), 30)
        except dex.FlowNotFoundError:
            await asyncio.sleep(0.02)
            continue
        assert result.status == dex.FlowStatus.COMPLETED, result.error_message
        return result
    raise AssertionError(f"Flow {flow_id} was not started")


class HeldTarget:
    """Never consumes, standing in for an application that stopped before its Flow started."""

    async def handle_trigger(
        self, context: TriggerContext, event: TriggerEvent[CheckoutSessionEvent]
    ) -> None:
        await context.cancellation.wait()
        context.cancellation.raise_if_cancelled()


async def record_without_consuming(body: bytes) -> None:
    """Act as a first process that records one checkout and stops before its Flow starts."""
    project = await load_from_environment()
    route = ProjectCheckoutSessionUpdatedTriggerRoute(BINDING_NAME, HeldTarget())
    held = await new_project_checkout_session_updated_endpoint_runner(project, CONNECTION_NAME, [route])
    try:
        async with running(held):
            assert await until_answered(held, body) == 200
        assert len(await project.trigger_inbox(INBOX_KEY).pending()) == 1
    finally:
        await held.aclose()
        await project.close()


@pytest.mark.asyncio
async def test_signed_checkout_survives_restart_and_redelivery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Replay a pending event after receiver restart, then deduplicate and filter live deliveries."""
    monkeypatch.setenv("DEX_CONNECTOR_CONFIG_FILE", str(write_project(tmp_path)))
    suffix = uuid4().hex
    event_id = "evt_" + suffix
    body = checkout_webhook(event_id)
    await record_without_consuming(body)
    project = await load_from_environment()
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    flow = CheckoutRecorderFlow()
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=20)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            receiver = await open_checkout_receiver(project, client, flow)
            try:
                async with running(receiver):
                    result = await wait_for_checkout_flow(client, "stripe-" + event_id)
                    assert result.single_output(CheckoutRecord) == CheckoutRecord(
                        event_id, "cs_fixture", "checkout.session.completed", "paid"
                    )
                    first_run = (await client.describe_flow("stripe-" + event_id)).run_id
                    application = CheckoutRecorderApplication(receiver)
                    assert await until_answered(application, body) == 200
                    assert await post_signed(application, body, "incorrect-secret") == 400
                    skipped = "evt_skip_" + suffix
                    assert (
                        await post_signed(application, checkout_webhook(skipped, "checkout.session.expired"))
                        == 200
                    )
                    sentinel = "evt_last_" + suffix
                    assert await post_signed(application, checkout_webhook(sentinel)) == 200
                    await wait_for_checkout_flow(client, "stripe-" + sentinel)
                    assert (await client.describe_flow("stripe-" + event_id)).run_id == first_run
                    with pytest.raises(dex.FlowNotFoundError):
                        await client.describe_flow("stripe-" + skipped)
                    assert not await project.trigger_inbox(INBOX_KEY).pending()
            finally:
                await receiver.aclose()
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await project.close()
