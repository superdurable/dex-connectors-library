# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Oracle NetSuite customer inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.oracle_netsuite import new_project_connection

from .flow import CONNECTION_NAME, CustomerFlow
from .operations import (
    CreateCustomerFlow,
    CreateVendorFlow,
    DeleteCustomerFlow,
    DeleteVendorFlow,
    GetVendorFlow,
    ListCustomersFlow,
    ListVendorsFlow,
    UpdateCustomerFlow,
    UpdateVendorFlow,
)


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Oracle NetSuite reads."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                CustomerFlow(connection),
                ListCustomersFlow(connection),
                CreateCustomerFlow(connection),
                UpdateCustomerFlow(connection),
                DeleteCustomerFlow(connection),
                ListVendorsFlow(connection),
                GetVendorFlow(connection),
                CreateVendorFlow(connection),
                UpdateVendorFlow(connection),
                DeleteVendorFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-oracle-netsuite-python-customer-blobs"),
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
