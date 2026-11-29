# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise creation recovery through a real Dex Worker and Client."""

import asyncio
import json
import os
import re
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.github import CreatedIssueComment, CreateIssueInput, new_project_connection

from .flow import CONNECTION_NAME, IssueFilingFlow

_ISSUES = "/repos/octocat/hello-world/issues"
_COMMENTS = _ISSUES + "/42/comments"


class _GitHubStandIn:
    def __init__(self) -> None:
        self.writes: dict[str, str] = {}
        self.issue_reads = 0
        self.comment_pages: list[int] = []

    def answer(self, request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer fixture-token"
        path = request.url.path
        if request.method == "POST":
            assert path in (_ISSUES, _COMMENTS)
            assert path not in self.writes, "duplicate write after GitHub accepted the first POST"
            assert "Idempotency-Key" not in request.headers
            body = json.loads(request.content)["body"]
            assert re.search(r"\n\n<!-- dex-connector-call: [0-9a-f]{64} -->$", body)
            self.writes[path] = body
            return httpx.Response(502)
        assert request.method == "GET"
        if path == "/user":
            return httpx.Response(200, json={"login": "octocat"})
        if path == _ISSUES:
            assert request.url.params["creator"] == "octocat"
            self.issue_reads += 1
            if self.issue_reads == 1:
                return httpx.Response(200, json=[])
            return httpx.Response(
                200,
                json=[
                    {
                        "number": 42,
                        "id": 42,
                        "node_id": "I_42",
                        "body": self.writes[path],
                        "title": "Bug",
                        "user": {"login": "octocat"},
                        "created_at": "2026-01-01T00:00:00Z",
                        "state": "open",
                    }
                ],
            )
        assert path == _COMMENTS
        page = int(request.url.params["page"])
        self.comment_pages.append(page)
        if page == 1:
            return httpx.Response(200, json=[], headers={"Link": '<?page=3>; rel="last"'})
        assert page == 3
        return httpx.Response(
            200,
            json=[
                {
                    "id": 999,
                    "body": self.writes[path],
                    "html_url": "https://github.com/octocat/hello-world/issues/42#issuecomment-999",
                    "user": {"login": "octocat"},
                    "created_at": "2026-01-01T00:00:00Z",
                }
            ],
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("send_limit", [None, 1], ids=["recover-on-retry", "single-send-cap"])
async def test_issue_filing_read_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, send_limit: int | None
) -> None:
    """Recover confirmed writes and stop at the per-Step cap when no match is visible."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    provider = _GitHubStandIn()
    config = tmp_path / "connections.json"
    config.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "github",
                        "connectionName": CONNECTION_NAME,
                        "provider": "github",
                        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/github/go",
                        "authMethodId": "github-oauth-repository",
                        "configuration": {},
                        "credentials": {
                            "auth_method": "github-oauth-repository",
                            "access_token": "fixture-token",
                            "oauth_client_id": "fixture-app",
                            "oauth_client_secret": "fixture-secret",
                            "refresh_token": "fixture-refresh",
                        },
                    }
                ],
                "triggerBindings": [],
            }
        )
    )
    config.chmod(0o600)
    monkeypatch.setenv("DEX_CONNECTOR_CONFIG_FILE", str(config))
    project = await load_from_environment()
    connection = new_project_connection(
        project, CONNECTION_NAME, httpx.AsyncClient(transport=httpx.MockTransport(provider.answer))
    )
    flow = IssueFilingFlow(connection, issue_send_limit=send_limit)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = f"github-filing-{uuid4().hex}"
            await client.start_flow(
                flow,
                flow_id,
                CreateIssueInput(
                    owner="octocat", repository="hello-world", title="Bug", body="Please triage"
                ),
            )
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=35)), 40)
            if send_limit == 1:
                assert result.status == dex.FlowStatus.FAILED
                assert "uncertain" in result.error_message
                assert list(provider.writes) == [_ISSUES] and provider.issue_reads == 1
            else:
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                comment = result.single_output(CreatedIssueComment)
                assert (comment.issue_number, comment.comment_id) == (42, 999)
                assert list(provider.writes) == [_ISSUES, _COMMENTS]
                assert provider.issue_reads == 2 and provider.comment_pages == [1, 3]
                assert (
                    provider.writes[_ISSUES].split("<!--")[1] != provider.writes[_COMMENTS].split("<!--")[1]
                )
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await connection.aclose()
        await project.close()
