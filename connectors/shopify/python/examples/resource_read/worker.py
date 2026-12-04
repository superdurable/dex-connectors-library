# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Shopify resource read Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.shopify import new_project_connection

from .flow import CONNECTION_NAME, ResourceReadFlow
from .operations import (
    CountOrdersFlow,
    CreateOrderFlow,
    CreateProductFlow,
    DeleteOrderFlow,
    DeleteProductFlow,
    GetProductFlow,
    ListOrdersFlow,
    ListProductsFlow,
    UpdateOrderFlow,
    UpdateProductFlow,
)


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Shopify resource Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ResourceReadFlow(connection),
                ListOrdersFlow(connection),
                CountOrdersFlow(connection),
                CreateOrderFlow(connection),
                UpdateOrderFlow(connection),
                DeleteOrderFlow(connection),
                GetProductFlow(connection),
                ListProductsFlow(connection),
                CreateProductFlow(connection),
                UpdateProductFlow(connection),
                DeleteProductFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-shopify-resource-read-blobs")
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
