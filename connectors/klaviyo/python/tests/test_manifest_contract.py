# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Register the runnable Python example with a mock connection."""

import dex
import pytest

from dex_connectors.klaviyo import Connection, new_connection_with_operations
from dex_connectors.klaviyo.klaviyomock import Mock
from examples.profile_event.flow import FLOW_TYPE, ProfileEventFlow


def test_example_registers_with_mock_connection() -> None:
    flow = ProfileEventFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_partial_profile_event_connection() -> None:
    """The existing two-operation bindings continue to work without a page query."""
    bound = Mock().connection()
    event = bound.create_event()
    lookup = bound.get_profile()
    for connection in (
        Connection(bound.reference, event, lookup),
        new_connection_with_operations(event, lookup, bound.reference),
    ):
        assert connection.create_event() is event
        assert connection.get_profile() is lookup
        with pytest.raises(ValueError, match="listProfiles is not bound"):
            connection.list_profiles()
