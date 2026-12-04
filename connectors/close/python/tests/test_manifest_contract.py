# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Register the runnable Python example with a mock connection."""

import dex

from dex_connectors.close.closemock import Mock
from examples.close_lookup.flow import FLOW_TYPE, CloseLookupFlow


def test_example_registers_with_mock_connection() -> None:
    flow = CloseLookupFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_positional_lead_connections_and_keyword_record_bindings() -> None:
    """Existing custom connections keep positional lead bindings when new Queries are added."""
    import pytest

    from dex_connectors.close import Connection, new_connection_with_operations

    bound = Mock().connection()
    direct = Connection(bound.reference, bound.list_leads(), bound.get_lead())
    injected = new_connection_with_operations(
        bound.list_leads(), bound.get_lead(), bound.reference, get_contact=bound.get_contact()
    )
    assert direct.get_lead() is bound.get_lead()
    assert injected.get_contact() is bound.get_contact()
    with pytest.raises(ValueError, match="listContacts"):
        injected.list_contacts()
