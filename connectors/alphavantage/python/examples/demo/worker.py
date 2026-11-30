# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Alpha Vantage demo Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.alphavantage import new_project_connection

from .flow import CONNECTION_NAME, DemoFlow
from .get_currency_exchange_rate import GetCurrencyExchangeRateFlow
from .get_market_status import GetMarketStatusFlow
from .get_time_series_daily import GetTimeSeriesDailyFlow
from .get_top_gainers_losers import GetTopGainersLosersFlow
from .search_symbols import SearchSymbolsFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve quote lookups."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                DemoFlow(connection),
                SearchSymbolsFlow(connection),
                GetTimeSeriesDailyFlow(connection),
                GetCurrencyExchangeRateFlow(connection),
                GetMarketStatusFlow(connection),
                GetTopGainersLosersFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-alphavantage-demo-blobs")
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
