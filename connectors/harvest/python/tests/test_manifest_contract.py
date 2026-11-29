# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Register the runnable Python example with a mock connection."""

import dex

from dex_connectors.harvest.harvestmock import Mock
from examples.harvest_lookup.flow import FLOW_TYPE, HarvestLookupFlow


def test_example_registers_with_mock_connection() -> None:
    flow = HarvestLookupFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_original_positional_connection_bindings() -> None:
    from dex_connectors.harvest import Connection, new_connection_with_operations

    scripted = Mock().connection()
    projects, entries = scripted.list_projects(), scripted.list_time_entries()
    for bound in (
        Connection(scripted.reference, projects, entries),
        new_connection_with_operations(projects, entries, scripted.reference),
    ):
        assert bound.list_projects() is projects
        assert bound.list_time_entries() is entries
    extended = new_connection_with_operations(
        projects,
        entries,
        scripted.reference,
        get_company=scripted.get_company(),
        delete_client=scripted.delete_client(),
    )
    assert extended.get_company() is scripted.get_company()
    assert extended.delete_client() is scripted.delete_client()
