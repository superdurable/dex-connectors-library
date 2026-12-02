# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Keap contact lookup Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.keap import new_project_connection

from . import bounded_writes, reads, writes
from .flow import CONNECTION_NAME, ContactReadFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Keap operations."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ContactReadFlow(connection),
                reads.ListContactsFlow(connection),
                reads.GetCompanyFlow(connection),
                reads.ListCompaniesFlow(connection),
                reads.GetContactNoteFlow(connection),
                reads.ListContactNotesFlow(connection),
                reads.ListContactTagsFlow(connection),
                reads.GetOrderFlow(connection),
                reads.ListOrdersFlow(connection),
                reads.GetProductFlow(connection),
                reads.ListProductsFlow(connection),
                reads.ListEmailsFlow(connection),
                reads.ListFilesFlow(connection),
                writes.UpsertContactFlow(connection),
                writes.DeleteContactFlow(connection),
                writes.UpdateCompanyFlow(connection),
                writes.DeleteCompanyFlow(connection),
                writes.UpdateContactNoteFlow(connection),
                writes.DeleteContactNoteFlow(connection),
                writes.ApplyContactTagFlow(connection),
                writes.RemoveContactTagFlow(connection),
                writes.UpdateOrderTitleFlow(connection),
                writes.DeleteOrderFlow(connection),
                writes.UpdateProductFlow(connection),
                writes.DeleteProductFlow(connection),
                writes.DeleteEmailRecordFlow(connection),
                writes.DeleteFileFlow(connection),
                bounded_writes.CreateCompanyFlow(connection),
                bounded_writes.CreateContactNoteFlow(connection),
                bounded_writes.CreateOrderFlow(connection),
                bounded_writes.CreateProductFlow(connection),
                bounded_writes.CreateEmailRecordFlow(connection),
                bounded_writes.SendEmailFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-keap-worker-inspection-blobs"),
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
