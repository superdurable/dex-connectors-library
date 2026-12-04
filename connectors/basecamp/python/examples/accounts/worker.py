# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Basecamp page Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.basecamp import new_project_connection

from .create_message import CreateMessageFlow
from .create_project import CreateProjectFlow
from .create_schedule_entry import CreateScheduleEntryFlow
from .create_todo import CreateTodoFlow
from .create_todo_list import CreateTodoListFlow
from .enroll_person import EnrollPersonFlow
from .flow import CONNECTION_NAME, AccountsFlow
from .resource_actions import ResourceActionFlow
from .resources import ResourceFlow
from .update_schedule_entry import UpdateScheduleEntryFlow
from .update_todo import UpdateTodoFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Basecamp account operations."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                AccountsFlow(connection),
                ResourceFlow(connection),
                ResourceActionFlow(connection),
                CreateProjectFlow(connection),
                CreateTodoListFlow(connection),
                CreateTodoFlow(connection),
                CreateMessageFlow(connection),
                CreateScheduleEntryFlow(connection),
                EnrollPersonFlow(connection),
                UpdateTodoFlow(connection),
                UpdateScheduleEntryFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-basecamp-python-page-blobs"),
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
