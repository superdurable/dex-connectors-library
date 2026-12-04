# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Smartsheet lookup Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.smartsheet import new_project_connection

from . import operations, write_flows
from .flow import CONNECTION_NAME, SmartsheetLookupFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Smartsheet lookups."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                SmartsheetLookupFlow(connection),
                operations.GetRowFlow(connection),
                operations.ListColumnsFlow(connection),
                operations.GetColumnFlow(connection),
                operations.GetFolderFlow(connection),
                operations.ListWorkspacesFlow(connection),
                operations.GetWorkspaceFlow(connection),
                write_flows.AddRowFlow(connection),
                write_flows.UpdateRowFlow(connection),
                write_flows.DeleteRowFlow(connection),
                write_flows.CreateSheetInWorkspaceFlow(connection),
                write_flows.CreateSheetInFolderFlow(connection),
                write_flows.UpdateSheetFlow(connection),
                write_flows.DeleteSheetFlow(connection),
                write_flows.AddColumnFlow(connection),
                write_flows.UpdateColumnFlow(connection),
                write_flows.DeleteColumnFlow(connection),
                write_flows.CreateFolderInWorkspaceFlow(connection),
                write_flows.CreateFolderInFolderFlow(connection),
                write_flows.UpdateFolderFlow(connection),
                write_flows.DeleteFolderFlow(connection),
                write_flows.CreateWorkspaceFlow(connection),
                write_flows.UpdateWorkspaceFlow(connection),
                write_flows.DeleteWorkspaceFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-smartsheet-lookup-blobs")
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
