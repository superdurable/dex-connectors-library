# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Register the runnable Python example with a mock connection."""

import dex

from dex_connectors.contentful import Connection, new_connection_with_operations
from dex_connectors.contentful.contentfulmock import Mock
from examples.sample_contentful.flow import FLOW_TYPE, SampleFlow


def test_example_registers_with_mock_connection() -> None:
    flow = SampleFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_entry_only_connections_keep_published_positional_signatures() -> None:
    bound = Mock().connection()
    get_entry, list_entries = bound.get_entry(), bound.list_entries()
    for connection in (
        Connection(bound.reference, get_entry, list_entries, None),
        new_connection_with_operations(get_entry, list_entries, bound.reference),
    ):
        assert connection.get_entry() is get_entry
        assert connection.list_entries() is list_entries
        dex.Registry([SampleFlow(connection)], allow_async_handlers=True)
