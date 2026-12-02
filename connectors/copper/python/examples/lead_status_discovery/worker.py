# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Copper lead status discovery Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.copper import new_project_connection

from . import limited_flows, operations, safe_flows
from .flow import CONNECTION_NAME, LeadStatusDiscoveryFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Copper Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                LeadStatusDiscoveryFlow(connection),
                operations.GetCompanyFlow(connection),
                operations.ListCompaniesFlow(connection),
                operations.GetPersonFlow(connection),
                operations.ListPeopleFlow(connection),
                operations.ListCustomerSourcesFlow(connection),
                operations.ListUsersFlow(connection),
                operations.ListTasksFlow(connection),
                operations.GetTaskFlow(connection),
                operations.ListProjectsFlow(connection),
                operations.GetProjectFlow(connection),
                operations.ListOpportunitiesFlow(connection),
                operations.GetOpportunityFlow(connection),
                operations.ListLeadsFlow(connection),
                safe_flows.UpdateCompanyFlow(connection),
                safe_flows.DeleteCompanyFlow(connection),
                safe_flows.UpdatePersonFlow(connection),
                safe_flows.DeletePersonFlow(connection),
                safe_flows.UpdateTaskFlow(connection),
                safe_flows.DeleteTaskFlow(connection),
                safe_flows.UpdateProjectFlow(connection),
                safe_flows.DeleteProjectFlow(connection),
                safe_flows.UpdateOpportunityFlow(connection),
                safe_flows.DeleteOpportunityFlow(connection),
                safe_flows.UpdateLeadFlow(connection),
                safe_flows.DeleteLeadFlow(connection),
                limited_flows.CreateCompanyFlow(connection),
                limited_flows.CreatePersonFlow(connection),
                limited_flows.CreateTaskFlow(connection),
                limited_flows.CreateProjectFlow(connection),
                limited_flows.CreateOpportunityFlow(connection),
                limited_flows.CreateLeadFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-copper-lead-status-discovery-blobs"),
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
