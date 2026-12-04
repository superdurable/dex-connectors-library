# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify the runnable Heap Flow uses generated identities."""

import dex
import pytest

from dex_connectors.heap import Connection, new_connection_with_operations
from dex_connectors.heap.heapmock import Mock
from examples.user_properties.account_properties import AccountPropertiesFlow
from examples.user_properties.event import EventFlow
from examples.user_properties.flow import FLOW_TYPE, UserPropertiesFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and example Flow agree on their identities."""
    flow = UserPropertiesFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_all_example_flows_bind_generated_mutations() -> None:
    """Register the operations provided by the generated three-operation mock."""
    connection = Mock().connection()
    dex.Registry([AccountPropertiesFlow(connection), EventFlow(connection)], allow_async_handlers=True)


def test_user_properties_only_connection_remains_usable() -> None:
    """Existing scripted bindings can register the original user-properties Flow."""
    mock = Mock()
    reference = mock.connection().reference
    for connection in (
        Connection(reference, mock.set_user_properties_script),
        new_connection_with_operations(mock.set_user_properties_script, reference),
    ):
        dex.Registry([UserPropertiesFlow(connection)], allow_async_handlers=True)
        with pytest.raises(ValueError, match="trackEvent is not bound"):
            connection.track_event()
