# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable Basecamp Python example with a mock connection."""

import dex
import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.basecamp import Connection, new_connection_with_operations
from dex_connectors.basecamp.basecampmock import Mock
from examples.accounts.flow import FLOW_TYPE, AccountsFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and handwritten Flow agree on their Dex identities."""
    flow = AccountsFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_account_only_injection_preserves_positional_calls() -> None:
    """Existing account-only bindings remain usable without resource read implementations."""
    reference = ConnectionRef("basecamp", "basecamp")
    accounts = Mock().connection().list_accounts()
    for connection in (Connection(reference, accounts), new_connection_with_operations(accounts, reference)):
        assert connection.list_accounts() is accounts
        with pytest.raises(ValueError, match="getProject"):
            connection.get_project()
