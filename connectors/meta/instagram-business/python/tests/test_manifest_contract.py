# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable Instagram Business Python Flow with a mock connection."""

from unittest.mock import Mock as ClientMock

import dex
import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.meta_instagram_business import Connection, new_connection, new_connection_with_operations
from dex_connectors.meta_instagram_business.instagrambusinessmock import Mock
from examples.media_list.account_media import AccountMediaFlow
from examples.media_list.flow import FLOW_TYPE, MediaListFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and checked-in Flow agree on their Dex identities."""
    flow = MediaListFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_listing_only_bindings_and_all_query_mock() -> None:
    reference = ConnectionRef("instagram-business", "instagram-business")
    mock = Mock()
    client = ClientMock(spec=["list_media", "aclose"])
    client.list_media.return_value = mock.list_media_script
    for connection in (
        new_connection(client, reference),
        Connection(reference, mock.list_media_script),
        new_connection_with_operations(mock.list_media_script, reference),
    ):
        assert connection.list_media() is mock.list_media_script
        dex.Registry([MediaListFlow(connection)], allow_async_handlers=True)
        with pytest.raises(ValueError, match="getMedia"):
            connection.get_media()
    dex.Registry([AccountMediaFlow(mock.connection())], allow_async_handlers=True)
