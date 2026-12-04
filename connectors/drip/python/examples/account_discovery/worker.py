# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Drip client discovery Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.drip import new_project_connection

from .flow import CONNECTION_NAME, AccountDiscoveryFlow
from .operations import (
    ActivateCampaignFlow,
    DeleteSubscriberFlow,
    GetCampaignFlow,
    ListCampaignsFlow,
    ListCampaignSubscribersFlow,
    ListSubscriberCampaignSubscriptionsFlow,
    ListSubscribersFlow,
    PauseCampaignFlow,
    RemoveSubscriberFromCampaignFlow,
    SubscribeToCampaignFlow,
    UnsubscribeSubscriberFromAllFlow,
    UpsertSubscriberFlow,
)


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Drip Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                AccountDiscoveryFlow(connection),
                ListCampaignsFlow(connection),
                GetCampaignFlow(connection),
                ActivateCampaignFlow(connection),
                PauseCampaignFlow(connection),
                ListCampaignSubscribersFlow(connection),
                ListSubscriberCampaignSubscriptionsFlow(connection),
                SubscribeToCampaignFlow(connection),
                RemoveSubscriberFromCampaignFlow(connection),
                UnsubscribeSubscriberFromAllFlow(connection),
                ListSubscribersFlow(connection),
                UpsertSubscriberFlow(connection),
                DeleteSubscriberFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-drip-client-discovery-blobs"),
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
