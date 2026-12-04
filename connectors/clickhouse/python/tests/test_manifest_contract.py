# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable ClickHouse Python Flow with its generated connection."""

import dex
import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.clickhouse import new_connection_with_operations
from dex_connectors.clickhouse.clickhousemock import Mock
from examples.table_inspection.flow import FLOW_TYPE, TableInspectionFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and example Flow agree on their identities."""
    flow = TableInspectionFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_table_only_binding_preserves_existing_callers() -> None:
    mock = Mock()
    reference = ConnectionRef("clickhouse", "clickhouse")
    binding = new_connection_with_operations(mock.list_tables_script, reference)
    assert binding.list_tables() is mock.list_tables_script
    with pytest.raises(ValueError, match="listColumns"):
        binding.list_columns()
    assert mock.connection().list_databases() is mock.list_databases_script
    assert mock.connection().list_columns() is mock.list_columns_script
