# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Excel approval decision Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.microsoft_excel import new_project_connection

from .discovery import (
    CreateWorksheetFlow,
    FindTableRowFlow,
    ListTableColumnsFlow,
    ListWorkbooksFlow,
    ListWorksheetsFlow,
)
from .flow import ApprovalDecisionFlow
from .models import CONNECTION_NAME


async def run_worker() -> None:
    """Load Dex Web's named connection and serve the approval Flow."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ApprovalDecisionFlow(connection),
                ListTableColumnsFlow(connection),
                FindTableRowFlow(connection),
                ListWorksheetsFlow(connection),
                ListWorkbooksFlow(connection),
                CreateWorksheetFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-excel-blobs")
        )
        cache = dex.open_blob_cache(dex.BlobCacheConfig(cache_directory, 1 << 28))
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


if __name__ == "__main__":
    asyncio.run(run_worker())
