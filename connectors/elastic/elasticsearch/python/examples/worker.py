# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for Elasticsearch create, lookup, and list Flows."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.elastic_elasticsearch import new_project_connection

from .document_delete.flow import DocumentDeleteFlow
from .document_index.flow import DocumentIndexFlow
from .document_search.flow import DocumentSearchFlow
from .create_index.flow import CreateIndexFlow
from .delete_index.flow import DeleteIndexFlow
from .get_index.flow import GetIndexFlow
from .list_indices.flow import ListIndicesFlow
from .get_document.flow import GetDocumentFlow
from .create_document.flow import CreateDocumentFlow
from .update_document.flow import UpdateDocumentFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and register ten Elasticsearch Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, "elasticsearch")
        registry = dex.Registry(
            [
                DocumentIndexFlow(connection),
                DocumentDeleteFlow(connection),
                DocumentSearchFlow(connection),
                CreateIndexFlow(connection),
                DeleteIndexFlow(connection),
                GetIndexFlow(connection),
                ListIndicesFlow(connection),
                GetDocumentFlow(connection),
                CreateDocumentFlow(connection),
                UpdateDocumentFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-elasticsearch-python-blobs")
        )
        cache = dex.open_blob_cache(dex.BlobCacheConfig(cache_directory, 1 << 30))
        worker = dex.AsyncWorker(
            registry,
            cache,
            dex.WorkerOptions(server_address=os.environ.get("DEX_FLOW_SERVICE_ADDRESS", "localhost:8801")),
        )
        async with worker:
            await worker.start()
    finally:
        if connection is not None:
            await connection.aclose()
        if cache is not None:
            cache.close()
        await project.close()


def main() -> None:
    """Run until the Worker stops or the process receives an interrupt."""
    asyncio.run(run_worker())


if __name__ == "__main__":
    main()
