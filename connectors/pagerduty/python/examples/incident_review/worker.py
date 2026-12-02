# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the PagerDuty incident review Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.pagerduty import new_project_connection

from .flow import CONNECTION_NAME, IncidentReviewFlow
from .operations import (
    CreateIncidentFlow,
    CreateIncidentNoteFlow,
    GetLogEntryFlow,
    GetUserFlow,
    ListIncidentNotesFlow,
    ListLogEntriesFlow,
    UpdateIncidentFlow,
)


async def run_worker() -> None:
    """Load the named Dex Web connection and serve incident reviews."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                IncidentReviewFlow(connection),
                ListIncidentNotesFlow(connection),
                ListLogEntriesFlow(connection),
                GetLogEntryFlow(connection),
                GetUserFlow(connection),
                UpdateIncidentFlow(connection),
                CreateIncidentFlow(connection),
                CreateIncidentNoteFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-pagerduty-incident-review-blobs")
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
