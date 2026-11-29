# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the GitHub issue updates Worker with a Dex project connection."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.github import new_project_connection

from .replace_issue_labels import ReplaceIssueLabelsFlow
from .set_issue_state import CONNECTION_NAME, SetIssueStateFlow


async def run() -> None:
    """Load the OAuth connection and serve issue update requests."""
    project = await load_from_environment()
    connection = new_project_connection(project, CONNECTION_NAME)
    cache = dex.open_blob_cache(
        dex.BlobCacheConfig(str(Path(tempfile.gettempdir()) / "dex-github-issue-update-blobs"), 1 << 30)
    )
    try:
        registry = dex.Registry(
            [SetIssueStateFlow(connection), ReplaceIssueLabelsFlow(connection)], allow_async_handlers=True
        )
        async with dex.AsyncWorker(
            registry,
            cache,
            dex.WorkerOptions(server_address=os.environ.get("DEX_FLOW_SERVICE_ADDRESS", "localhost:8801")),
        ) as worker:
            await worker.start()
    finally:
        cache.close()
        await connection.aclose()
        await project.close()


if __name__ == "__main__":
    asyncio.run(run())
