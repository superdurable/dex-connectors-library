# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable ActiveCampaign Python example with a mock connection."""

import dex
import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.activecampaign import Connection, new_connection_with_operations
from dex_connectors.activecampaign.activecampaignmock import Mock
from examples.contact_inspection.flow import FLOW_TYPE, ContactInspectionFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and handwritten Flow agree on their Dex identities."""
    flow = ContactInspectionFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_original_scripted_connection_signature() -> None:
    """A contact-only script can still bind positional operations and register a contact Flow."""
    mock = Mock()
    reference = ConnectionRef("activecampaign", "activecampaign")
    for connection in (
        Connection(reference, mock.list_contacts_script, mock.get_contact_script),
        new_connection_with_operations(mock.list_contacts_script, mock.get_contact_script, reference),
    ):
        assert connection.get_contact() is mock.get_contact_script
        dex.Registry([ContactInspectionFlow(connection)], allow_async_handlers=True)
        with pytest.raises(ValueError, match="getAccount is not bound"):
            connection.get_account()
