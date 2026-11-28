# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Record the status carried by one verified Stripe Checkout Session event."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import TriggerBindingDefinition, TriggerEvent

from dex_connectors.stripe import CheckoutSessionEvent, define_checkout_session_updated_trigger_binding

CONNECTION_NAME = "stripe"
BINDING_NAME = "checkout-events"
FLOW_TYPE = "StripeCheckoutRecorderPython"


@dataclass(frozen=True, slots=True)
class CheckoutRecord:
    """Event and session identifiers plus the payment status reported by Stripe."""

    event_id: str = field(metadata={"dex_json_name": "eventId"})
    session_id: str = field(metadata={"dex_json_name": "sessionId"})
    event_type: str = field(metadata={"dex_json_name": "eventType"})
    payment_status: str = field(metadata={"dex_json_name": "paymentStatus"})


def accept_checkout(event: TriggerEvent[CheckoutSessionEvent]) -> bool:
    """Record every verified delivery selected by the binding."""
    return bool(event.payload.session.id)


def resolve_flow_id(event: TriggerEvent[CheckoutSessionEvent]) -> str:
    """Map Stripe retries of one event to the same Flow."""
    return "stripe-" + event.id


def map_to_flow_input(event: TriggerEvent[CheckoutSessionEvent]) -> CheckoutRecord:
    """Select the fields this application needs."""
    return CheckoutRecord(
        event.id, event.payload.session.id, event.payload.type, event.payload.session.payment_status
    )


# dex:group group-id:checkout group-label:"Stripe Checkout"
# dex:explanation text:"Return the payment status from the verified Checkout Session event."
class RecordCheckout(dex.Step[CheckoutRecord]):
    def get_step_type(self) -> str:
        return "RecordCheckout"

    def execute(self, context: dex.Context, input: CheckoutRecord) -> dex.StepDecision:
        return dex.graceful_complete(input)


class CheckoutRecorderFlow(dex.Flow[CheckoutRecord]):
    """Complete once per Stripe event ID, including repeated deliveries."""

    def __init__(self) -> None:
        self._record = RecordCheckout()

    def get_flow_type(self) -> str:
        return "StripeCheckoutRecorderPython"

    def get_steps(self) -> dex.StepList[CheckoutRecord]:
        return dex.StepList.start_step(self._record)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()

    def get_connector_trigger_bindings(self) -> list[TriggerBindingDefinition]:
        return [
            define_checkout_session_updated_trigger_binding(
                connection_name="stripe", binding_name="checkout-events"
            )
        ]
