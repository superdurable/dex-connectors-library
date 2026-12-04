# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Sentry issue review Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.sentry import new_project_connection

from . import operations
from .flow import CONNECTION_NAME, IssueReviewFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Sentry Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                IssueReviewFlow(connection),
                operations.CreateTeamFlow(connection),
                operations.GetTeamFlow(connection),
                operations.ListTeamsFlow(connection),
                operations.UpdateTeamFlow(connection),
                operations.DeleteTeamFlow(connection),
                operations.CreateReleaseFlow(connection),
                operations.GetReleaseFlow(connection),
                operations.ListReleasesFlow(connection),
                operations.UpdateReleaseFlow(connection),
                operations.DeleteReleaseFlow(connection),
                operations.CreateProjectFlow(connection),
                operations.AssignIssueFlow(connection),
                operations.DeleteIssueFlow(connection),
                operations.RenameProjectFlow(connection),
                operations.DeleteProjectFlow(connection),
                operations.ListIssueEventsFlow(connection),
                operations.GetIssueEventFlow(connection),
                operations.ListProjectsFlow(connection),
                operations.GetProjectFlow(connection),
                operations.ListOrganizationsFlow(connection),
                operations.CreateOrganizationFlow(connection),
                operations.GetOrganizationFlow(connection),
                operations.UpdateOrganizationFlow(connection),
                operations.UpdateIssueFlow(connection),
                operations.UpdateProjectFlow(connection),
                operations.ListProjectEventsFlow(connection),
                operations.GetProjectEventFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR", str(Path(tempfile.gettempdir()) / "dex-sentry-issue-review-blobs")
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
