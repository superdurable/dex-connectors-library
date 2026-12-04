# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Freshsales contact discovery Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.freshworks_freshsales import new_project_connection

from . import creates, reads, writes
from .flow import CONNECTION_NAME, ContactViewDiscoveryFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Freshsales operations."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ContactViewDiscoveryFlow(connection),
                reads.ListContactsFlow(connection),
                reads.ListAccountViewsFlow(connection),
                reads.GetAccountFlow(connection),
                reads.ListAccountsFlow(connection),
                reads.ListDealViewsFlow(connection),
                reads.GetDealFlow(connection),
                reads.ListDealsFlow(connection),
                reads.GetAppointmentFlow(connection),
                reads.ListAppointmentsFlow(connection),
                reads.GetSalesActivityFlow(connection),
                reads.ListSalesActivitiesFlow(connection),
                writes.UpdateContactFlow(connection),
                writes.DeleteContactFlow(connection),
                writes.UpdateAccountFlow(connection),
                writes.DeleteAccountFlow(connection),
                writes.UpdateDealFlow(connection),
                writes.DeleteDealFlow(connection),
                writes.UpdateNoteFlow(connection),
                writes.DeleteNoteFlow(connection),
                writes.UpdateAppointmentFlow(connection),
                writes.DeleteAppointmentFlow(connection),
                writes.UpdateSalesActivityFlow(connection),
                writes.DeleteSalesActivityFlow(connection),
                creates.CreateContactFlow(connection),
                creates.CreateAccountFlow(connection),
                creates.CreateDealFlow(connection),
                creates.CreateNoteFlow(connection),
                creates.CreateAppointmentFlow(connection),
                creates.CreateSalesActivityFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-freshsales-contact-view-discovery-blobs"),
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
