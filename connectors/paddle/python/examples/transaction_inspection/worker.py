# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Paddle transaction inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.paddle import new_project_connection

from . import limited_flows, operations, safe_flows
from .flow import CONNECTION_NAME, TransactionInspectionFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Paddle Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                TransactionInspectionFlow(connection),
                operations.ListCustomersFlow(connection),
                operations.GetCustomerFlow(connection),
                operations.ListDiscountsFlow(connection),
                operations.GetDiscountFlow(connection),
                operations.ListProductsFlow(connection),
                operations.GetProductFlow(connection),
                operations.ListPricesFlow(connection),
                operations.GetPriceFlow(connection),
                operations.ListTransactionsFlow(connection),
                operations.ListSubscriptionsFlow(connection),
                operations.GetSubscriptionFlow(connection),
                safe_flows.UpdateCustomerFlow(connection),
                safe_flows.ArchiveCustomerFlow(connection),
                safe_flows.UpdateDiscountFlow(connection),
                safe_flows.ArchiveDiscountFlow(connection),
                safe_flows.UpdateProductFlow(connection),
                safe_flows.ArchiveProductFlow(connection),
                safe_flows.UpdatePriceFlow(connection),
                safe_flows.ArchivePriceFlow(connection),
                safe_flows.UpdateTransactionFlow(connection),
                safe_flows.CancelTransactionFlow(connection),
                safe_flows.SetNextBillingDateFlow(connection),
                limited_flows.CreateCustomerFlow(connection),
                limited_flows.CreateDiscountFlow(connection),
                limited_flows.CreateProductFlow(connection),
                limited_flows.CreatePriceFlow(connection),
                limited_flows.CreateTransactionFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-paddle-transaction-inspection-blobs"),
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
