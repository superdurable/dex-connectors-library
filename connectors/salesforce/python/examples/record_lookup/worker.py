# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Salesforce record lookup Flow on a Dex Worker."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.salesforce import new_project_connection

from .contact_lifecycle import ContactLifecycleFlow
from .flow import CONNECTION_NAME, RecordLookupFlow


async def run_worker() -> None:
    """Load the Dex Web connection and serve record lookup Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [RecordLookupFlow(connection), ContactLifecycleFlow(connection)], allow_async_handlers=True
        )
        cache_dir = Path(
            os.environ.get(
                "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-salesforce-record-lookup")
            )
        )
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(cache_dir), 64 * 1024 * 1024))
        worker = dex.AsyncWorker(
            registry,
            cache,
            dex.WorkerOptions(server_address=os.environ.get("DEX_SERVER_ADDRESS", "localhost:8801")),
        )
        async with worker:
            await worker.start()
    finally:
        if connection is not None:
            await connection.aclose()
        if cache is not None:
            cache.close()
        await project.close()


if __name__ == "__main__":
    asyncio.run(run_worker())
