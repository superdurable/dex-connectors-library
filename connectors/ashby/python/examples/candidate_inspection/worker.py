# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Ashby candidate inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.ashby import new_project_connection

from . import bounded_writes, reads, writes
from .flow import CONNECTION_NAME, CandidateInspectionFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Ashby operations."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                CandidateInspectionFlow(connection),
                reads.ListApplicationFeedbackFlow(connection),
                reads.ListInterviewsFlow(connection),
                reads.GetInterviewFlow(connection),
                reads.ListInterviewSchedulesFlow(connection),
                reads.GetInterviewScheduleFlow(connection),
                reads.ListApplicationsFlow(connection),
                reads.GetApplicationFlow(connection),
                reads.ListJobsFlow(connection),
                reads.GetJobFlow(connection),
                reads.SearchJobsFlow(connection),
                reads.ListCandidateNotesFlow(connection),
                reads.ListCandidateProjectsFlow(connection),
                reads.SearchCandidatesFlow(connection),
                reads.ListCandidatesFlow(connection),
                writes.SubmitApplicationFeedbackFlow(connection),
                writes.CancelInterviewScheduleFlow(connection),
                writes.CancelInterviewEventFlow(connection),
                writes.TransferApplicationFlow(connection),
                writes.SetApplicationSourceFlow(connection),
                writes.DeleteApplicationFlow(connection),
                writes.UpdateJobTitleFlow(connection),
                writes.SetJobStatusFlow(connection),
                writes.AddCandidateProjectFlow(connection),
                writes.RemoveCandidateProjectFlow(connection),
                writes.AddCandidateTagFlow(connection),
                writes.RemoveCandidateTagFlow(connection),
                writes.UpdateCandidateFlow(connection),
                bounded_writes.RequestApplicationFeedbackFlow(connection),
                bounded_writes.CreateInterviewScheduleFlow(connection),
                bounded_writes.CreateApplicationFlow(connection),
                bounded_writes.ChangeApplicationStageFlow(connection),
                bounded_writes.CreateJobFlow(connection),
                bounded_writes.CreateCandidateNoteFlow(connection),
                bounded_writes.CreateCandidateFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-ashby-candidate-inspection-blobs"),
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
