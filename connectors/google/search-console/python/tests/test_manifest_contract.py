# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable Google Search Console Python Flow with a mock connection."""

import dex

from dex_connectors.google_search_console.searchconsolemock import Mock
from examples.sites.flow import FLOW_TYPE, SitesFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and checked-in Flow agree on their Dex identities."""
    flow = SitesFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_original_list_sites_positional_binding() -> None:
    """The original listSites-only application still registers unchanged."""
    from dex_connectors.google_search_console import Connection, new_connection_with_operations

    full = Mock().connection()
    for binding in (
        Connection(full.reference, full.list_sites()),
        new_connection_with_operations(full.list_sites(), full.reference),
    ):
        dex.Registry([SitesFlow(binding)], allow_async_handlers=True)
        assert binding.list_sites() is full.list_sites()
