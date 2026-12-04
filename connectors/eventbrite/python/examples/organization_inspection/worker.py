# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Eventbrite organization inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.eventbrite import new_project_connection

from .flow import CONNECTION_NAME, OrganizationInspectionFlow
from .operations import (
    CancelEventFlow,
    CopyEventFlow,
    CreateEventFlow,
    CreateTicketClassFlow,
    DeleteEventFlow,
    GetEventFlow,
    GetOrderFlow,
    GetTicketClassFlow,
    ListAttendeesByEventFlow,
    ListAttendeesByOrganizationFlow,
    ListOrdersByEventFlow,
    ListOrdersByOrganizationFlow,
    ListTicketClassesFlow,
    PublishEventFlow,
    UnpublishEventFlow,
    UpdateEventFlow,
    UpdateTicketClassFlow,
)


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Eventbrite Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                OrganizationInspectionFlow(connection),
                GetEventFlow(connection),
                PublishEventFlow(connection),
                CreateEventFlow(connection),
                CopyEventFlow(connection),
                UpdateEventFlow(connection),
                UnpublishEventFlow(connection),
                CancelEventFlow(connection),
                DeleteEventFlow(connection),
                ListAttendeesByEventFlow(connection),
                ListAttendeesByOrganizationFlow(connection),
                GetOrderFlow(connection),
                ListOrdersByEventFlow(connection),
                ListOrdersByOrganizationFlow(connection),
                GetTicketClassFlow(connection),
                ListTicketClassesFlow(connection),
                UpdateTicketClassFlow(connection),
                CreateTicketClassFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-eventbrite-organization-inspection-blobs"),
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
