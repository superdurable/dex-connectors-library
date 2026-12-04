# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Register the runnable Python example with a mock connection."""

import dex
from dex_connectors.sdk import ConnectionRef

from dex_connectors.tmdb import Connection, new_connection_with_operations
from dex_connectors.tmdb.tmdbmock import Mock
from examples.movie_search.flow import FLOW_TYPE, MovieSearchFlow


def test_example_registers_with_mock_connection() -> None:
    flow = MovieSearchFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_original_movie_bindings_remain_positional() -> None:
    reference = ConnectionRef("tmdb", "tmdb")
    configured = Mock().connection()
    search = configured.search_movies()
    lookup = configured.get_movie()
    for connection in (
        Connection(reference, search, lookup),
        new_connection_with_operations(search, lookup, reference),
    ):
        assert connection.search_movies() is search
        assert connection.get_movie() is lookup
