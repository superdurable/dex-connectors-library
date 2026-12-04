# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Meta Ads Insights ad inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.meta_ads_insights import new_project_connection

from .flow import CONNECTION_NAME, AdInspectionFlow
from .get_insights import GetInsightsFlow
from .list_ad_sets import ListAdSetsFlow
from .list_ads import ListAdsFlow
from .list_campaigns import ListCampaignsFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Meta Ads Insights reads."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                AdInspectionFlow(connection),
                ListAdsFlow(connection),
                ListAdSetsFlow(connection),
                ListCampaignsFlow(connection),
                GetInsightsFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-meta-ads-insights-media-blobs"),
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
