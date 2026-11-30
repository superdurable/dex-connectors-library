# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Spotify catalog and playlist Flows with one Dex project connection."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.spotify import new_project_connection

from ..catalog.flow import SpotifyCatalogFlow
from .flow import CONNECTION_NAME, PlaylistFlow


async def run() -> None:
    """Load Spotify OAuth configuration and serve both Flows."""
    project = await load_from_environment()
    connection = new_project_connection(project, CONNECTION_NAME)
    cache = dex.open_blob_cache(
        dex.BlobCacheConfig(str(Path(tempfile.gettempdir()) / "dex-spotify-python-blobs"), 1 << 30)
    )
    try:
        flow = PlaylistFlow(connection)
        registry = dex.Registry([flow, SpotifyCatalogFlow(connection)], allow_async_handlers=True)
        async with dex.AsyncWorker(
            registry,
            cache,
            dex.WorkerOptions(server_address=os.environ.get("DEX_FLOW_SERVICE_ADDRESS", "localhost:8801")),
        ) as worker:
            await worker.start()
    finally:
        cache.close()
        await connection.aclose()
        await project.close()


if __name__ == "__main__":
    asyncio.run(run())
