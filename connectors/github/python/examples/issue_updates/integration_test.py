# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise both issue updates and verify exact resends across a Dex retry."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.github import (
    ReplacedIssueLabels,
    ReplaceIssueLabelsInput,
    SetIssueStateInput,
    UpdatedIssueState,
    new_project_connection,
)

from .replace_issue_labels import ReplaceIssueLabelsFlow
from .set_issue_state import CONNECTION_NAME, SetIssueStateFlow


@pytest.mark.asyncio
async def test_retry_absolute_updates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Repeat the same PATCH after an unusable success and the same PUT after a 503."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: dict[str, list[bytes]] = {"PATCH": [], "PUT": []}

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer fixture-token"
        assert "idempotency-key" not in request.headers
        calls = requests[request.method]
        calls.append(request.content)
        if request.method == "PATCH":
            assert request.url.path == "/repos/octocat/hello-world/issues/42"
            assert json.loads(request.content) == {"state": "closed", "state_reason": "completed"}
            if len(calls) == 1:
                return httpx.Response(200, json={"number": 43})
            return httpx.Response(
                200,
                json={
                    "number": 42,
                    "node_id": "I_42",
                    "state": "closed",
                    "state_reason": "completed",
                    "updated_at": "2026-01-01T00:00:00Z",
                },
            )
        assert request.url.path == "/repos/octocat/hello-world/issues/42/labels"
        assert json.loads(request.content) == {"labels": []}
        return httpx.Response(503) if len(calls) == 1 else httpx.Response(200, json=[])

    connections_file = tmp_path / "connections.json"
    connections_file.write_text(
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
                            "oauth_client_id": "fixture-app",
                            "oauth_client_secret": "fixture-secret",
                            "access_token": "fixture-token",
                            "refresh_token": "fixture-refresh",
                        },
                    }
                ],
                "triggerBindings": [],
            }
        )
    )
    connections_file.chmod(0o600)
    monkeypatch.setenv("DEX_CONNECTOR_CONFIG_FILE", str(connections_file))
    project = await load_from_environment()
    connection = new_project_connection(
        project, CONNECTION_NAME, httpx.AsyncClient(transport=httpx.MockTransport(answer))
    )
    state_flow, labels_flow = SetIssueStateFlow(connection), ReplaceIssueLabelsFlow(connection)
    registry = dex.Registry([state_flow, labels_flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as dex_client:
            state_id, labels_id = f"issue-state-{uuid4().hex}", f"issue-labels-{uuid4().hex}"
            await dex_client.start_flow(
                state_flow, state_id, SetIssueStateInput("octocat", "hello-world", 42, "closed", "completed")
            )
            await dex_client.start_flow(
                labels_flow, labels_id, ReplaceIssueLabelsInput("octocat", "hello-world", 42, ())
            )
            state, labels = await asyncio.wait_for(
                asyncio.gather(
                    dex_client.wait_for_flow(state_id, timedelta(seconds=40)),
                    dex_client.wait_for_flow(labels_id, timedelta(seconds=40)),
                ),
                timeout=45,
            )
            assert state.status == dex.FlowStatus.COMPLETED, state.error_message
            assert labels.status == dex.FlowStatus.COMPLETED, labels.error_message
            updated = state.single_output(UpdatedIssueState)
            assert (updated.number, updated.state, updated.state_reason) == (42, "closed", "completed")
            assert labels.single_output(ReplacedIssueLabels) == ReplacedIssueLabels(
                42, (), "https://github.com/octocat/hello-world/issues/42"
            )
            for calls in requests.values():
                assert len(calls) == 2 and calls[0] == calls[1]
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await connection.aclose()
        await project.close()
