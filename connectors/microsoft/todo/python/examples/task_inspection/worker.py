# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Microsoft To Do task inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.microsoft_todo import new_project_connection

from .get_linked_resource_flow import GetLinkedResourceFlow
from .get_task_flow import GetTaskFlow
from .get_task_list_flow import GetTaskListFlow
from .list_linked_resources_flow import ListLinkedResourcesFlow
from .lists_flow import CONNECTION_NAME, TaskListsInspectionFlow
from .tasks_flow import TasksInspectionFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Microsoft To Do reads."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                TaskListsInspectionFlow(connection),
                TasksInspectionFlow(connection),
                GetTaskListFlow(connection),
                GetTaskFlow(connection),
                ListLinkedResourcesFlow(connection),
                GetLinkedResourceFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-microsoft-todo-python-blobs"),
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
