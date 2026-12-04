# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Outlook Calendar event read example."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.microsoft_outlook_calendar import new_project_connection

from .flow import CONNECTION_NAME, ReadOutlookEventFlow
from .operations import (
    CreateCalendarFlow,
    DeleteCalendarFlow,
    DeleteEventFlow,
    GetCalendarFlow,
    ListCalendarsFlow,
    UpdateCalendarFlow,
)


async def run_worker() -> None:
    """Load one Dex Web connection and serve event read Flows."""
    project = await load_from_environment()
    connection = None
    blob_cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ReadOutlookEventFlow(connection),
                ListCalendarsFlow(connection),
                GetCalendarFlow(connection),
                CreateCalendarFlow(connection),
                UpdateCalendarFlow(connection),
                DeleteCalendarFlow(connection),
                DeleteEventFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-outlook-event-read-blobs")
        )
        blob_cache = dex.open_blob_cache(dex.BlobCacheConfig(cache_directory, 1 << 30))
        worker = dex.AsyncWorker(
            registry,
            blob_cache,
            dex.WorkerOptions(server_address=os.environ.get("DEX_SERVER_ADDRESS", "localhost:8801")),
        )
        async with worker:
            await worker.start()
    finally:
        if connection is not None:
            await connection.aclose()
        if blob_cache is not None:
            blob_cache.close()
        await project.close()


if __name__ == "__main__":
    asyncio.run(run_worker())
