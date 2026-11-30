# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify custom document-operation bindings retain their original positional API."""

import pytest

import dex_connectors.elastic_elasticsearch as elasticsearch
from dex_connectors.elastic_elasticsearch.elasticsearchmock import Mock


def test_original_document_bindings_and_optional_get_index() -> None:
    full = Mock().connection()
    original = (full.index_document(), full.delete_document(), full.search_documents())
    direct = elasticsearch.Connection(full.reference, *original)
    partial = elasticsearch.new_connection_with_operations(
        *original, full.reference, get_index=full.get_index()
    )
    assert direct.index_document() is original[0]
    assert direct.delete_document() is original[1]
    assert direct.search_documents() is original[2]
    with pytest.raises(ValueError, match="bind get_index"):
        direct.get_index()
    assert partial.get_index() is full.get_index()
