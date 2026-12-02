# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Bitbucket management operations through a real Dex Worker."""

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

from dex_connectors.atlassian_bitbucket import (
    Branch,
    BranchPage,
    BranchRefInput,
    Client,
    Config,
    CreateBranchInput,
    CreatePullRequestCommentInput,
    CreatePullRequestInput,
    CreateRepositoryInput,
    Credentials,
    DeletedBranch,
    DeletedPullRequestComment,
    DeletedRepository,
    DeleteRepositoryInput,
    GetPullRequestInput,
    GetRepositoryInput,
    ListBranchesInput,
    PullRequest,
    PullRequestActionInput,
    PullRequestComment,
    PullRequestCommentIDInput,
    PullRequestCommentPage,
    Repository,
    UpdatePullRequestCommentInput,
    UpdatePullRequestTitleInput,
    UpdateRepositoryInput,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CreateBranchFlow,
    CreatePullRequestCommentFlow,
    CreatePullRequestFlow,
    CreateRepositoryFlow,
    DeclinePullRequestFlow,
    DeleteBranchFlow,
    DeletePullRequestCommentFlow,
    DeleteRepositoryFlow,
    GetBranchFlow,
    GetPullRequestCommentFlow,
    GetPullRequestFlow,
    GetRepositoryFlow,
    ListBranchesFlow,
    ListPullRequestCommentsFlow,
    MergePullRequestFlow,
    ResolvePullRequestCommentFlow,
    UnresolvePullRequestCommentFlow,
    UpdatePullRequestCommentFlow,
    UpdatePullRequestTitleFlow,
    UpdateRepositoryFlow,
)

ROOT = Path(__file__).parents[6]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_atlassian_bitbucket_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Bitbucket creation through Dex."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/atlassian/bitbucket/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("bitbucket", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848/2.0"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create_comment = CreatePullRequestCommentFlow(connection)
        get_pull_request = GetPullRequestFlow(connection)
        update_comment = UpdatePullRequestCommentFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListBranchesFlow(connection), ListBranchesInput, BranchPage, "listBranches-listed"),
            (GetBranchFlow(connection), BranchRefInput, Branch, "getBranch-found"),
            (CreateBranchFlow(connection), CreateBranchInput, Branch, "createBranch-created"),
            (DeleteBranchFlow(connection), BranchRefInput, DeletedBranch, "deleteBranch-deleted"),
            (
                ListPullRequestCommentsFlow(connection),
                PullRequestActionInput,
                PullRequestCommentPage,
                "listPullRequestComments-listed",
            ),
            (
                GetPullRequestCommentFlow(connection),
                PullRequestCommentIDInput,
                PullRequestComment,
                "getPullRequestComment-found",
            ),
            (
                create_comment,
                CreatePullRequestCommentInput,
                PullRequestComment,
                "createPullRequestComment-created",
            ),
            (
                update_comment,
                UpdatePullRequestCommentInput,
                PullRequestComment,
                "updatePullRequestComment-updated",
            ),
            (
                DeletePullRequestCommentFlow(connection),
                PullRequestCommentIDInput,
                DeletedPullRequestComment,
                "deletePullRequestComment-deleted",
            ),
            (
                ResolvePullRequestCommentFlow(connection),
                PullRequestCommentIDInput,
                PullRequestComment,
                "resolvePullRequestComment-noContentConfirmed",
            ),
            (
                UnresolvePullRequestCommentFlow(connection),
                PullRequestCommentIDInput,
                PullRequestComment,
                "unresolvePullRequestComment-noContentConfirmed",
            ),
            (
                CreatePullRequestFlow(connection),
                CreatePullRequestInput,
                PullRequest,
                "createPullRequest-created",
            ),
            (
                MergePullRequestFlow(connection),
                PullRequestActionInput,
                PullRequest,
                "mergePullRequest-conflictConfirmed",
            ),
            (
                DeclinePullRequestFlow(connection),
                PullRequestActionInput,
                PullRequest,
                "declinePullRequest-conflictConfirmed",
            ),
            (CreateRepositoryFlow(connection), CreateRepositoryInput, Repository, "createRepository-created"),
            (UpdateRepositoryFlow(connection), UpdateRepositoryInput, Repository, "updateRepository-updated"),
            (
                DeleteRepositoryFlow(connection),
                DeleteRepositoryInput,
                DeletedRepository,
                "deleteRepository-confirmed-204",
            ),
            (GetRepositoryFlow(connection), GetRepositoryInput, Repository, "getRepository-success"),
            (get_pull_request, GetPullRequestInput, PullRequest, "getPullRequest-success"),
            (
                UpdatePullRequestTitleFlow(connection),
                UpdatePullRequestTitleInput,
                PullRequest,
                "updatePullRequestTitle-success",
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
                exact_flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
                    (get_pull_request, GetPullRequestInput, PullRequest, "getPullRequest-exact-int64"),
                    (
                        update_comment,
                        UpdatePullRequestCommentInput,
                        PullRequestComment,
                        "updatePullRequestComment-exact-int64",
                    ),
                ]
                for flow, input_type, output_type, name in [*flows, *exact_flows]:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"bitbucket-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    recorder.assert_complete()
                created = scenarios["createPullRequestComment-created"]
                unavailable = {
                    **scenarios["createPullRequestComment-unavailable"]["exchanges"][0],
                    "status": 503,
                }
                case = {
                    **created,
                    "exchanges": [unavailable, *created["exchanges"]],
                    "expected": {**created["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                request = codecs.resolve(CreatePullRequestCommentInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"bitbucket-create-retry-{uuid4().hex}"
                await client.start_flow(create_comment, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                recorder.assert_complete()

                ambiguous = scenarios["createPullRequestComment-unavailable"]["exchanges"][0]
                uncertain = scenarios["createPullRequestComment-uncertain"]
                case = {
                    **uncertain,
                    "exchanges": [ambiguous] * 3,
                    "expected": {**uncertain["expected"], "requestCount": 3},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                flow_id = f"bitbucket-create-uncertain-{uuid4().hex}"
                await client.start_flow(create_comment, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                recorder.assert_complete()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
