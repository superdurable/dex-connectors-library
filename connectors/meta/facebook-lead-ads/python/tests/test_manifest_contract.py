# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable Facebook Lead Ads Python Flow with a mock connection."""

import dex
import pytest

from dex_connectors.meta_facebook_lead_ads import Connection, new_connection_with_operations
from dex_connectors.meta_facebook_lead_ads.facebookleadadsmock import Mock
from examples.lead_forms.flow import FLOW_TYPE, LeadFormsFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and checked-in Flow agree on their Dex identities."""
    flow = LeadFormsFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_existing_positional_connections_register_original_flow() -> None:
    """The two-query API keeps its constructor, factory, and original Step bindings."""
    bound = Mock().connection()
    for connection in (
        Connection(bound.reference, bound.list_lead_forms(), bound.get_lead(), None),
        new_connection_with_operations(bound.list_lead_forms(), bound.get_lead(), bound.reference),
    ):
        dex.Registry([LeadFormsFlow(connection)], allow_async_handlers=True)
        assert connection.get_lead() is bound.get_lead()
        with pytest.raises(ValueError, match="list_leads"):
            connection.list_leads()
