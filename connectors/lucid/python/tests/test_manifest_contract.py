# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable Lucid Python Flow with its generated connection."""

import dex
import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.lucid import Connection, new_connection_with_operations
from dex_connectors.lucid.lucidmock import Mock
from examples.document_discovery.flow import FLOW_TYPE, DocumentDiscoveryFlow
from examples.document_discovery.search_details import SearchDocumentDetailsFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and example Flow agree on their identities."""
    flow = DocumentDiscoveryFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_existing_listing_only_bindings_and_all_query_mock() -> None:
    reference = ConnectionRef("lucid", "lucid")
    mock = Mock()
    for connection in (
        Connection(reference, mock.list_documents_script),
        new_connection_with_operations(mock.list_documents_script, reference),
    ):
        assert connection.list_documents() is mock.list_documents_script
        dex.Registry([DocumentDiscoveryFlow(connection)], allow_async_handlers=True)
        with pytest.raises(ValueError, match="getDocument"):
            connection.get_document()
    dex.Registry([SearchDocumentDetailsFlow(mock.connection())], allow_async_handlers=True)
