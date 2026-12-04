# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the packaged issue page Query across a real Worker retry."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.github import Client, Config, Credentials, IssuePage, ListIssuesInput, new_connection

from .flow import CONNECTION_NAME, RepositoryIssuesFlow


@pytest.mark.asyncio
async def test_issue_page_retries_and_excludes_pull_requests(tmp_path: Path) -> None:
    """Recover from a 503 and keep GitHub pagination after filtering pull requests."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "GET"
        assert request.url.path == "/repos/octocat/hello-world/issues"
        assert dict(request.url.params) == {
            "per_page": "30",
            "page": "1",
            "state": "open",
            "direction": "desc",
            "sort": "created",
        }
        assert request.headers["authorization"] == "Bearer fixture-token"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            headers={"X-OAuth-Scopes": "repo", "Link": '<?page=2>; rel="next"'},
            json=[
                {"pull_request": {}},
                {
                    "number": 12,
                    "state": "open",
                    "title": "Bug",
                    "body": "修复🧪",
                    "node_id": "I_12",
                    "created_at": "2026-01-01T00:00:00Z",
                    "updated_at": "2026-01-01T00:00:00Z",
                },
            ],
        )

    reference = ConnectionRef("github", CONNECTION_NAME)
    source = StaticCredentialProvider(
        {
            reference: Credentials(
                auth_method_id="github-oauth-repository",
                access_token=SecretString("fixture-token"),
            )
        }
    )
    provider = Client(Config(), source, httpx.AsyncClient(transport=httpx.MockTransport(answer)))
    connection = new_connection(provider, reference)
    flow = RepositoryIssuesFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = f"github-issue-page-{uuid4().hex}"
            await client.start_flow(
                flow, flow_id, ListIssuesInput("octocat", "hello-world", max_body_characters=2)
            )
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
            page = result.single_output(IssuePage)
            assert page.next_page == 2 and len(page.issues) == 1
            issue = page.issues[0]
            assert (issue.number, issue.body, issue.body_truncated) == (12, "修复", True)
            assert len(requests) == 2
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await connection.aclose()
