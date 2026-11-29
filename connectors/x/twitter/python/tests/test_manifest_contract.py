# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the runnable X Python Flow with its generated connection."""

import dex

from dex_connectors.x_twitter.xmock import Mock
from examples.post_inspection.flow import FLOW_TYPE, PostInspectionFlow


def test_example_registers_with_mock_connection() -> None:
    """The generated Step and example Flow agree on their identities."""
    flow = PostInspectionFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_legacy_get_post_binding_and_full_mock() -> None:
    """Both scripted Post-only connections and the complete generated mock support real Step factories."""
    from dex_connectors.x_twitter import Connection, new_connection_with_operations
    from examples.post_inspection.author_posts import AuthorPostsFlow

    mock = Mock().connection()
    for binding in (
        Connection(mock.reference, mock.get_post()),
        new_connection_with_operations(mock.get_post(), mock.reference),
    ):
        assert binding.get_post() is mock.get_post()
        dex.Registry([PostInspectionFlow(binding)], allow_async_handlers=True)
    dex.Registry([AuthorPostsFlow(mock)], allow_async_handlers=True)
