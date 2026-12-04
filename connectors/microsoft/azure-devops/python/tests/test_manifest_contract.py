# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable AzureDevOps Python example with a mock connection."""

import dex
import pytest

from dex_connectors.microsoft_azure_devops import Connection, new_connection_with_operations
from dex_connectors.microsoft_azure_devops.azuredevopsmock import Mock
from examples.project_discovery.flow import FLOW_TYPE, ProjectDiscoveryFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and handwritten Flow agree on their Dex identities."""
    flow = ProjectDiscoveryFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_existing_positional_connections_register_original_flow() -> None:
    """The two-query API keeps its constructor, factory, and original Step bindings."""
    bound = Mock().connection()
    for connection in (
        Connection(bound.reference, bound.list_projects(), bound.get_work_item(), None),
        new_connection_with_operations(bound.list_projects(), bound.get_work_item(), bound.reference),
    ):
        dex.Registry([ProjectDiscoveryFlow(connection)], allow_async_handlers=True)
        assert connection.get_work_item() is bound.get_work_item()
        with pytest.raises(ValueError, match="query_work_items"):
            connection.query_work_items()
