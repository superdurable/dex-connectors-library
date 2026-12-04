# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Register the runnable Python example with a mock connection."""

import dex
import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.coda import Connection, new_connection_with_operations
from dex_connectors.coda.codamock import Mock
from examples.sample_coda.flow import FLOW_TYPE, SampleFlow


def test_example_registers_with_mock_connection() -> None:
    flow = SampleFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_legacy_row_only_connections() -> None:
    """Existing callers may bind just the two row operations positionally."""
    mock = Mock()
    reference = ConnectionRef("coda", "coda")
    for bound in (
        Connection(reference, mock.list_rows_script, mock.get_row_script),
        new_connection_with_operations(mock.list_rows_script, mock.get_row_script, reference),
    ):
        assert bound.get_row() is mock.get_row_script
        assert bound.list_rows() is mock.list_rows_script
        with pytest.raises(ValueError, match="list_docs"):
            bound.list_docs()
