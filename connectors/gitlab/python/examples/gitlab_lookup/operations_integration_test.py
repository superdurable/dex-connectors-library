# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the GitLab issue, release, repository, and user project Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.gitlab import (
    Client,
    Config,
    CreateIssueCommentInput,
    CreateIssueInput,
    CreateReleaseInput,
    Credentials,
    DeleteIssueOutput,
    DeleteReleaseOutput,
    EditIssueInput,
    GetIssueInput,
    GetReleaseInput,
    Issue,
    IssueComment,
    ListReleasesInput,
    ListRepositoryTreeInput,
    ListUserProjectsInput,
    Release,
    ReleasesPage,
    RepositoryTreePage,
    UpdateReleaseInput,
    UserProjectsPage,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateIssueCommentFlow,
    CreateIssueFlow,
    CreateReleaseFlow,
    DeleteIssueFlow,
    DeleteReleaseFlow,
    EditIssueFlow,
    GetIssueFlow,
    GetReleaseFlow,
    ListReleasesFlow,
    ListRepositoryTreeFlow,
    ListUserProjectsFlow,
    LockIssueFlow,
    UpdateReleaseFlow,
)


@pytest.mark.asyncio
async def test_gitlab_operation_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including release deletion read-back."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/gitlab/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "createIssue": "createIssue-success",
        "createIssueComment": "createIssueComment-success",
        "getIssue": "getIssue-exact-identifiers",
        "editIssue": "editIssue-success",
        "lockIssue": "lockIssue-success",
        "deleteIssue": "deleteIssue-success",
        "createRelease": "createRelease-created",
        "getRelease": "getRelease-found",
        "listReleases": "listReleases-listed",
        "updateRelease": "updateRelease-clear-notes",
        "deleteRelease": "deleteRelease-malformedThenAbsent",
        "listRepositoryTree": "listRepositoryTree-listed",
        "listUserProjects": "listUserProjects-listed",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        if "form" in exchange:
            assert parse_qs(request.content.decode(), keep_blank_values=True) == exchange["form"]
        else:
            payload = json.loads(request.content) if request.content else None
            assert payload == exchange.get("requestBody")
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("gitlab", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-accesstoken"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (CreateIssueFlow(connection), CreateIssueInput, Issue, "createIssue"),
            (CreateIssueCommentFlow(connection), CreateIssueCommentInput, IssueComment, "createIssueComment"),
            (GetIssueFlow(connection), GetIssueInput, Issue, "getIssue"),
            (EditIssueFlow(connection), EditIssueInput, Issue, "editIssue"),
            (LockIssueFlow(connection), GetIssueInput, Issue, "lockIssue"),
            (DeleteIssueFlow(connection), GetIssueInput, DeleteIssueOutput, "deleteIssue"),
            (CreateReleaseFlow(connection), CreateReleaseInput, Release, "createRelease"),
            (GetReleaseFlow(connection), GetReleaseInput, Release, "getRelease"),
            (ListReleasesFlow(connection), ListReleasesInput, ReleasesPage, "listReleases"),
            (UpdateReleaseFlow(connection), UpdateReleaseInput, Release, "updateRelease"),
            (DeleteReleaseFlow(connection), GetReleaseInput, DeleteReleaseOutput, "deleteRelease"),
            (
                ListRepositoryTreeFlow(connection),
                ListRepositoryTreeInput,
                RepositoryTreePage,
                "listRepositoryTree",
            ),
            (ListUserProjectsFlow(connection), ListUserProjectsInput, UserProjectsPage, "listUserProjects"),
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
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"gitlab-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
