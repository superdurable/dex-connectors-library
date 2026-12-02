# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Creatio contact inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.creatio import new_project_connection

from . import operations
from .flow import CONNECTION_NAME, ContactInspectionFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Creatio Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ContactInspectionFlow(connection),
                operations.GetLeadFlow(connection),
                operations.ListLeadsFlow(connection),
                operations.CreateLeadFlow(connection),
                operations.UpdateLeadFlow(connection),
                operations.DeleteLeadFlow(connection),
                operations.GetAccountFlow(connection),
                operations.ListAccountsFlow(connection),
                operations.CreateAccountFlow(connection),
                operations.UpdateAccountFlow(connection),
                operations.DeleteAccountFlow(connection),
                operations.GetOpportunityFlow(connection),
                operations.ListOpportunitiesFlow(connection),
                operations.CreateOpportunityFlow(connection),
                operations.UpdateOpportunityFlow(connection),
                operations.DeleteOpportunityFlow(connection),
                operations.GetActivityFlow(connection),
                operations.ListActivitiesFlow(connection),
                operations.CreateActivityFlow(connection),
                operations.UpdateActivityFlow(connection),
                operations.DeleteActivityFlow(connection),
                operations.ListContactsFlow(connection),
                operations.CreateContactFlow(connection),
                operations.UpdateContactFlow(connection),
                operations.DeleteContactFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-creatio-contact-inspection-blobs"),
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
