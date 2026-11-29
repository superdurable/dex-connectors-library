# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Preserve injected GitHub connections from the six-Query release."""

import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.github import Connection, new_connection_with_operations
from dex_connectors.github.githubmock import Mock


def test_six_query_bindings_remain_positional() -> None:
    """Existing applications can inject just their original operations."""
    mock = Mock("fixture").connection()
    reference = ConnectionRef("github", "fixture")
    original = (
        mock.get_authenticated_profile(),
        mock.list_public_repositories(),
        mock.list_merged_pull_requests(),
        mock.list_pull_request_files(),
        mock.list_releases(),
        mock.list_commits(),
    )
    for connection in (
        new_connection_with_operations(*original, reference),
        Connection(reference, *original),
    ):
        assert connection.get_authenticated_profile() is original[0]
        assert connection.list_commits() is original[-1]
        with pytest.raises(ValueError, match="list_issues"):
            connection.list_issues()

    partial = new_connection_with_operations(
        *original, reference, replace_issue_labels=mock.replace_issue_labels()
    )
    assert partial.replace_issue_labels() is mock.replace_issue_labels()
    with pytest.raises(ValueError, match="set_issue_state"):
        partial.set_issue_state()
