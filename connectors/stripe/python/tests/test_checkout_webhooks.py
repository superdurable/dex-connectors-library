# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay signed HTTP requests through the same public receiver as a consuming application."""

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import dex
import pytest
from dex_connectors.sdk import (
    ConnectionRef,
    SecretString,
    StaticCredentialProvider,
    TriggerContext,
    TriggerDeliveryAbortedError,
    TriggerEvent,
)

from dex_connectors import stripe

CASES = json.loads(
    (Path(__file__).resolve().parents[4] / "conformance/connectors/stripe/checkout_webhooks.json").read_text()
)
CLOCK = datetime.fromtimestamp(1700000000, UTC)


class CheckoutTarget:
    def __init__(self) -> None:
        self.received: asyncio.Queue[TriggerEvent[stripe.CheckoutSessionEvent]] = asyncio.Queue()

    async def handle_trigger(
        self, context: TriggerContext, event: TriggerEvent[stripe.CheckoutSessionEvent]
    ) -> None:
        await self.received.put(event)


@pytest.mark.parametrize("scenario", CASES, ids=lambda scenario: scenario["name"])
async def test_go_webhook_scenario(scenario: dict[str, Any]) -> None:
    reference = ConnectionRef("stripe", "payments")
    credentials = stripe.Credentials(
        SecretString("inert"), None if scenario.get("noSecret") else SecretString("checkout-test-only")
    )
    client = stripe.Client(
        stripe.Config(webhook_max_body_bytes=scenario.get("maxBodyBytes", 1_048_576)),
        StaticCredentialProvider({reference: credentials}),
        now=lambda: CLOCK,
    )
    connection = stripe.new_connection(client, reference)
    handler = stripe.checkout_session_updated_webhook_handler(connection)
    target = CheckoutTarget()
    runner = stripe.new_checkout_session_updated_trigger(
        connection=connection,
        binding_name="checkout",
        target=target,
        configuration=stripe.CheckoutSessionUpdatedTriggerConfiguration(
            event_types=scenario.get("eventTypes", [])
        ),
    )
    context = TriggerContext()
    unfiltered = CheckoutTarget()
    other_runner = stripe.new_checkout_session_updated_trigger(
        connection=connection,
        binding_name="all-events",
        target=unfiltered,
        configuration=stripe.CheckoutSessionUpdatedTriggerConfiguration(),
    )
    running = [asyncio.create_task(source.run(context)) for source in (runner, other_runner)]
    try:
        async with asyncio.timeout(5):
            while handler.running_source_count() != 2:
                await asyncio.sleep(0)
        response = await handler.handle_request(
            "POST", "/webhooks/stripe", [("Stripe-Signature", scenario["header"])], scenario["body"].encode()
        )
        assert response.status == scenario["status"]
        if "payload" in scenario:
            event = await asyncio.wait_for(target.received.get(), 5)
            assert (event.id, event.occurred_at) == ("evt_fixture", CLOCK)
            encoded = dex.CodecRegistry().resolve(stripe.CheckoutSessionEvent).encode(event.payload)
            assert isinstance(encoded.data, str)
            assert json.loads(encoded.data) == scenario["payload"]
        all_events_payload = scenario.get("unfilteredPayload", scenario.get("payload"))
        if all_events_payload:
            unfiltered_event = await asyncio.wait_for(unfiltered.received.get(), 5)
            encoded = (
                dex.CodecRegistry().resolve(stripe.CheckoutSessionEvent).encode(unfiltered_event.payload)
            )
            assert isinstance(encoded.data, str)
            assert json.loads(encoded.data) == all_events_payload
        assert unfiltered.received.empty()
        assert target.received.empty()
    finally:
        context.cancellation.cancel()
        for task in running:
            with pytest.raises(TriggerDeliveryAbortedError):
                await task
        await client.aclose()


@pytest.mark.parametrize("event_types", [("charge.succeeded",), ("checkout.session.completed",) * 2])
def test_invalid_checkout_session_event_filters(event_types: tuple[str, ...]) -> None:
    with pytest.raises(ValueError, match="unique, supported"):
        stripe.validate_checkout_session_updated_trigger_configuration(
            stripe.CheckoutSessionUpdatedTriggerConfiguration(event_types)
        )
