# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Recurly account inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.recurly import new_project_connection

from .flow import CONNECTION_NAME, AccountInspectionFlow
from .operations import (
    CancelSubscriptionFlow,
    CreateAccountFlow,
    CreatePlanFlow,
    DeletePlanFlow,
    GetInvoiceFlow,
    GetPlanFlow,
    GetSubscriptionFlow,
    ListAccountsFlow,
    ListInvoicesFlow,
    ListPlansFlow,
    ListSubscriptionsFlow,
    ReactivateAccountFlow,
    ReactivateSubscriptionFlow,
    RenamePlanFlow,
    SetAccountTimeZoneFlow,
)


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Recurly Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                AccountInspectionFlow(connection),
                ListInvoicesFlow(connection),
                GetInvoiceFlow(connection),
                ListPlansFlow(connection),
                GetPlanFlow(connection),
                CreatePlanFlow(connection),
                RenamePlanFlow(connection),
                DeletePlanFlow(connection),
                ListSubscriptionsFlow(connection),
                GetSubscriptionFlow(connection),
                CancelSubscriptionFlow(connection),
                ReactivateSubscriptionFlow(connection),
                ListAccountsFlow(connection),
                SetAccountTimeZoneFlow(connection),
                ReactivateAccountFlow(connection),
                CreateAccountFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-recurly-account-inspection-blobs"),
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
