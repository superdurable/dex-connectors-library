# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Lever opportunity inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.lever import new_project_connection

from . import operations, write_flows
from .flow import CONNECTION_NAME, OpportunityInspectionFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Lever Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                OpportunityInspectionFlow(connection),
                operations.ListOpportunitiesFlow(connection),
                operations.GetPostingFlow(connection),
                operations.ListPostingsFlow(connection),
                operations.GetNoteFlow(connection),
                operations.ListNotesFlow(connection),
                operations.GetInterviewFlow(connection),
                operations.ListInterviewsFlow(connection),
                operations.GetUserFlow(connection),
                operations.ListUsersFlow(connection),
                write_flows.UpdateOpportunityStageFlow(connection),
                write_flows.SetOpportunityArchiveStateFlow(connection),
                write_flows.UpdatePostingFlow(connection),
                write_flows.UpdateNoteFlow(connection),
                write_flows.DeleteNoteFlow(connection),
                write_flows.UpdateInterviewFlow(connection),
                write_flows.DeleteInterviewFlow(connection),
                write_flows.UpdateUserFlow(connection),
                write_flows.DeactivateUserFlow(connection),
                write_flows.ReactivateUserFlow(connection),
                write_flows.CreateOpportunityFlow(connection),
                write_flows.CreatePostingFlow(connection),
                write_flows.CreateNoteFlow(connection),
                write_flows.CreateInterviewFlow(connection),
                write_flows.CreateUserFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-lever-opportunity-inspection-blobs"),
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
