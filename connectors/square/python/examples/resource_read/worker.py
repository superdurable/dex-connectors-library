# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Square resource read Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.square import new_project_connection

from . import payment_writes, reads, resource_writes
from .flow import CONNECTION_NAME, ResourceReadFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Square resource reads."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ResourceReadFlow(connection),
                reads.ListRefundsFlow(connection),
                reads.GetRefundFlow(connection),
                reads.ListCustomersFlow(connection),
                reads.SearchCustomersFlow(connection),
                reads.GetCustomerFlow(connection),
                reads.SearchOrdersFlow(connection),
                reads.GetOrderFlow(connection),
                reads.ListCatalogObjectsFlow(connection),
                reads.SearchCatalogObjectsFlow(connection),
                reads.GetCatalogObjectFlow(connection),
                reads.RetrieveInventoryCountFlow(connection),
                reads.ListInvoicesFlow(connection),
                reads.GetInvoiceFlow(connection),
                reads.ListLocationsFlow(connection),
                reads.GetLocationFlow(connection),
                payment_writes.CreatePaymentFlow(connection),
                payment_writes.UpdatePaymentFlow(connection),
                payment_writes.CancelPaymentFlow(connection),
                payment_writes.CompletePaymentFlow(connection),
                payment_writes.RefundPaymentFlow(connection),
                resource_writes.CreateCustomerFlow(connection),
                resource_writes.UpdateCustomerFlow(connection),
                resource_writes.DeleteCustomerFlow(connection),
                resource_writes.CreateOrderFlow(connection),
                resource_writes.UpdateOrderFlow(connection),
                resource_writes.UpsertCatalogObjectFlow(connection),
                resource_writes.DeleteCatalogObjectFlow(connection),
                resource_writes.CreateInvoiceFlow(connection),
                resource_writes.UpdateInvoiceFlow(connection),
                resource_writes.PublishInvoiceFlow(connection),
                resource_writes.CancelInvoiceFlow(connection),
                resource_writes.DeleteInvoiceFlow(connection),
                resource_writes.SetInventoryPhysicalCountFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-square-resource-read-blobs")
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
