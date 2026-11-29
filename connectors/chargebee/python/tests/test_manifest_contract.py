# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable Chargebee Python Flow with its generated connection."""

import dex

from dex_connectors.chargebee.chargebeemock import Mock
from examples.subscription_inspection.flow import FLOW_TYPE, SubscriptionInspectionFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and example Flow agree on their identities."""
    flow = SubscriptionInspectionFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_subscription_only_binding_preserves_positional_arguments() -> None:
    """Existing consumers can bind the single Query and run the original Flow."""
    from dex_connectors.sdk import ConnectionRef

    from dex_connectors.chargebee import Connection, new_connection_with_operations

    subscription = Mock().connection().get_subscription()
    reference = ConnectionRef("chargebee", "chargebee")
    for bound in (
        Connection(reference, subscription),
        new_connection_with_operations(subscription, reference),
    ):
        assert bound.get_subscription() is subscription
        dex.Registry([SubscriptionInspectionFlow(bound)], allow_async_handlers=True)
