# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable Pinterest Python example with a mock connection."""

import dex

from dex_connectors.pinterest.pinterestmock import Mock
from examples.pins.flow import FLOW_TYPE, PinsFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and handwritten Flow agree on their Dex identities."""
    flow = PinsFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_original_pin_only_connection_constructor() -> None:
    """Existing positional bindings continue to support the original example Flow."""
    from dex_connectors.pinterest import Connection, new_connection_with_operations

    full = Mock().connection()
    for binding in (
        Connection(full.reference, full.list_pins()),
        new_connection_with_operations(full.list_pins(), full.reference),
    ):
        assert binding.list_pins() is full.list_pins()
        dex.Registry([PinsFlow(binding)], allow_async_handlers=True)
