# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run ZendeskSupport management operations through a real Dex Worker."""

import asyncio
import json
import os
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.sentry import (
    AssignIssueInput,
    Client,
    Config,
    CreateOrganizationInput,
    CreateProjectInput,
    CreateReleaseInput,
    CreateTeamInput,
    Credentials,
    DeletedIssue,
    DeletedProject,
    DeletedRelease,
    DeletedTeam,
    DeleteIssueInput,
    DeleteProjectInput,
    DeleteReleaseInput,
    DeleteTeamInput,
    GetIssueEventInput,
    GetOrganizationInput,
    GetProjectEventInput,
    GetProjectInput,
    GetReleaseInput,
    GetTeamInput,
    Issue,
    IssueEvent,
    IssueEventPage,
    ListIssueEventsInput,
    ListOrganizationsInput,
    ListProjectEventsInput,
    ListProjectsInput,
    ListReleasesInput,
    ListTeamsInput,
    Organization,
    OrganizationPage,
    Project,
    ProjectPage,
    Release,
    ReleasePage,
    RenameProjectInput,
    Team,
    TeamPage,
    UpdateIssueInput,
    UpdateOrganizationInput,
    UpdateProjectInput,
    UpdateReleaseInput,
    UpdateTeamInput,
    new_connection,
)

from . import operations
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_sentry_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Sentry creation through Dex."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/sentry/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("sentry", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-secret-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        create_project = operations.CreateProjectFlow(connection)
        update_project = operations.UpdateProjectFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (operations.CreateTeamFlow(connection), CreateTeamInput, Team, "createTeam-success"),
            (operations.GetTeamFlow(connection), GetTeamInput, Team, "getTeam-success"),
            (operations.ListTeamsFlow(connection), ListTeamsInput, TeamPage, "listTeams-success"),
            (operations.UpdateTeamFlow(connection), UpdateTeamInput, Team, "updateTeam-success"),
            (operations.DeleteTeamFlow(connection), DeleteTeamInput, DeletedTeam, "deleteTeam-success"),
            (operations.CreateReleaseFlow(connection), CreateReleaseInput, Release, "createRelease-success"),
            (operations.GetReleaseFlow(connection), GetReleaseInput, Release, "getRelease-success"),
            (operations.ListReleasesFlow(connection), ListReleasesInput, ReleasePage, "listReleases-success"),
            (operations.UpdateReleaseFlow(connection), UpdateReleaseInput, Release, "updateRelease-success"),
            (
                operations.DeleteReleaseFlow(connection),
                DeleteReleaseInput,
                DeletedRelease,
                "deleteRelease-success",
            ),
            (create_project, CreateProjectInput, Project, "createProject-success"),
            (operations.AssignIssueFlow(connection), AssignIssueInput, Issue, "assignIssue-success"),
            (operations.DeleteIssueFlow(connection), DeleteIssueInput, DeletedIssue, "deleteIssue-success"),
            (operations.RenameProjectFlow(connection), RenameProjectInput, Project, "renameProject-success"),
            (
                operations.DeleteProjectFlow(connection),
                DeleteProjectInput,
                DeletedProject,
                "deleteProject-success",
            ),
            (
                operations.ListIssueEventsFlow(connection),
                ListIssueEventsInput,
                IssueEventPage,
                "listIssueEvents-success",
            ),
            (
                operations.GetIssueEventFlow(connection),
                GetIssueEventInput,
                IssueEvent,
                "getIssueEvent-success",
            ),
            (operations.ListProjectsFlow(connection), ListProjectsInput, ProjectPage, "listProjects-success"),
            (operations.GetProjectFlow(connection), GetProjectInput, Project, "getProject-success"),
            (
                operations.ListOrganizationsFlow(connection),
                ListOrganizationsInput,
                OrganizationPage,
                "listOrganizations-success",
            ),
            (
                operations.CreateOrganizationFlow(connection),
                CreateOrganizationInput,
                Organization,
                "createOrganization-success",
            ),
            (
                operations.GetOrganizationFlow(connection),
                GetOrganizationInput,
                Organization,
                "getOrganization-success",
            ),
            (
                operations.UpdateOrganizationFlow(connection),
                UpdateOrganizationInput,
                Organization,
                "updateOrganization-success",
            ),
            (operations.UpdateIssueFlow(connection), UpdateIssueInput, Issue, "updateIssue-success"),
            (update_project, UpdateProjectInput, Project, "updateProject-success"),
            (
                operations.ListProjectEventsFlow(connection),
                ListProjectEventsInput,
                IssueEventPage,
                "listProjectEvents-success",
            ),
            (
                operations.GetProjectEventFlow(connection),
                GetProjectEventInput,
                IssueEvent,
                "getProjectEvent-success",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                codecs = dex.CodecRegistry()
                exact_case: tuple[dex.Flow[Any], type[object], type[object], str] = (
                    update_project,
                    UpdateProjectInput,
                    Project,
                    "updateProject-exact-digest-delays",
                )
                for flow, input_type, output_type, name in [*flows, exact_case]:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"sentry-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                created = scenarios["createProject-success"]
                unavailable = {**scenarios["createProject-5xx"]["exchanges"][0], "status": 503}
                case = {
                    **created,
                    "exchanges": [unavailable, *created["exchanges"]],
                    "expected": {**created["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                request = codecs.resolve(CreateProjectInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"sentry-create-retry-{uuid4().hex}"
                await client.start_flow(create_project, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message

                case = scenarios["createProject-send-cap"]
                recorder = ExchangeRecorder(case, case["callId"], "")
                flow_id = f"sentry-create-uncertain-{uuid4().hex}"
                await client.start_flow(create_project, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
