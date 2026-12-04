# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Vercel resource and tracking Flows."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.vercel import (
    CancelDeploymentInput,
    Client,
    Config,
    CreateProjectInput,
    Credentials,
    DeletedDeployment,
    DeleteDeploymentInput,
    DeletedProject,
    DeleteProjectInput,
    Deployment,
    GetProjectInput,
    ListProjectDomainsInput,
    ListProjectsInput,
    Project,
    ProjectDomain,
    ProjectDomainInput,
    ProjectDomainsPage,
    ProjectsPage,
    RemovedProjectDomain,
    UpdateProjectDomainInput,
    UpdateProjectInput,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    AddProjectDomainFlow,
    CancelDeploymentFlow,
    CreateProjectFlow,
    DeleteDeploymentFlow,
    DeleteProjectFlow,
    GetProjectDomainFlow,
    GetProjectFlow,
    ListProjectDomainsFlow,
    ListProjectsFlow,
    RemoveProjectDomainFlow,
    UpdateProjectDomainFlow,
    UpdateProjectFlow,
    VerifyProjectDomainFlow,
)


@pytest.mark.asyncio
async def test_vercel_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a creation retry."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/vercel/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "cancelDeployment": "cancelDeployment-exact-timestamp",
        "deleteDeployment": "deleteDeployment-deleted",
        "listProjects": "listProjects-exact-cursor",
        "getProject": "getProject-found",
        "createProject": "createProject-created",
        "updateProject": "updateProject-updated",
        "deleteProject": "deleteProject-deleted",
        "listProjectDomains": "listProjectDomains-exact-cursor",
        "getProjectDomain": "getProjectDomain-success",
        "addProjectDomain": "addProjectDomain-success",
        "updateProjectDomain": "updateProjectDomain-success",
        "removeProjectDomain": "removeProjectDomain-success",
        "verifyProjectDomain": "verifyProjectDomain-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    retry_targets = {("POST", "/v9/projects"), ("POST", "/v10/projects/prj_meridian1/domains")}
    received: list[tuple[str, str]] = []
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["method"], exchange["path"]] = exchange

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path)
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        assert "Idempotency-Key" not in request.headers
        received.append(target)
        if target in retry_targets and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("vercel", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-accesstoken"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (CancelDeploymentFlow(connection), CancelDeploymentInput, Deployment, "cancelDeployment"),
            (DeleteDeploymentFlow(connection), DeleteDeploymentInput, DeletedDeployment, "deleteDeployment"),
            (ListProjectsFlow(connection), ListProjectsInput, ProjectsPage, "listProjects"),
            (GetProjectFlow(connection), GetProjectInput, Project, "getProject"),
            (CreateProjectFlow(connection), CreateProjectInput, Project, "createProject"),
            (UpdateProjectFlow(connection), UpdateProjectInput, Project, "updateProject"),
            (DeleteProjectFlow(connection), DeleteProjectInput, DeletedProject, "deleteProject"),
            (
                ListProjectDomainsFlow(connection),
                ListProjectDomainsInput,
                ProjectDomainsPage,
                "listProjectDomains",
            ),
            (GetProjectDomainFlow(connection), ProjectDomainInput, ProjectDomain, "getProjectDomain"),
            (AddProjectDomainFlow(connection), ProjectDomainInput, ProjectDomain, "addProjectDomain"),
            (
                UpdateProjectDomainFlow(connection),
                UpdateProjectDomainInput,
                ProjectDomain,
                "updateProjectDomain",
            ),
            (
                RemoveProjectDomainFlow(connection),
                ProjectDomainInput,
                RemovedProjectDomain,
                "removeProjectDomain",
            ),
            (VerifyProjectDomainFlow(connection), ProjectDomainInput, ProjectDomain, "verifyProjectDomain"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as dex_client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, operation in flows:
                    case = cases[operation]
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"vercel-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, *retry_targets])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
