# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Reddit Python Flow."""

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

from dex_connectors.reddit import (
    Client,
    CommentPage,
    Config,
    Credentials,
    GetPostInput,
    GetSubredditInput,
    GetSubredditRulesInput,
    GetUserInput,
    ListPostCommentsInput,
    ListSubredditPostsInput,
    ListSubredditsInput,
    Post,
    PostPage,
    SearchPostsInput,
    SearchSubredditsInput,
    Subreddit,
    SubredditPage,
    SubredditRules,
    UserProfile,
    new_connection,
)

from .flow import CONNECTION_NAME, PostFlow
from .operations import (
    GetSubredditFlow,
    GetSubredditRulesFlow,
    GetUserFlow,
    ListPostCommentsFlow,
    ListSubredditPostsFlow,
    ListSubredditsFlow,
    SearchPostsFlow,
    SearchSubredditsFlow,
)


@pytest.mark.asyncio
async def test_post_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-reddit-token"
        assert request.url.path == "/api/info"
        assert request.url.params["id"] == "t3_abc123"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "kind": "Listing",
                "data": {
                    "children": [
                        {
                            "kind": "t3",
                            "data": {
                                "name": "t3_abc123",
                                "title": "Example post",
                                "subreddit": "example",
                                "permalink": "/r/example/comments/abc123/example_post/",
                                "score": 42,
                            },
                        }
                    ]
                },
            },
        )

    reference = ConnectionRef("reddit", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-reddit-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(reddit_username="example", base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = PostFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"reddit-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetPostInput("t3_abc123"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(Post).id == "t3_abc123"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_reddit_read_flows(tmp_path: Path) -> None:
    """Run every new resource Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/reddit/scenarios.json"
    cases = {
        "Reddit" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"]
        in (case["operation"] + "-found", case["operation"] + "-listed", case["operation"] + "-searched")
    }
    replies = {case["exchanges"][0]["path"]: case["exchanges"][0] for case in cases.values()}
    comment_attempts = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal comment_attempts
        assert request.headers["Authorization"] == "Bearer synthetic-reddit-token"
        exchange = replies[request.url.path]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        if request.url.path.startswith("/comments/"):
            comment_attempts += 1
            if comment_attempts == 1:
                return httpx.Response(503)
        return httpx.Response(200, content=exchange["body"])

    reference = ConnectionRef("reddit", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-reddit-token"),
        SecretString("synthetic-refresh"),
    )
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345", reddit_username="example"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (GetUserFlow(connection), GetUserInput, UserProfile),
            (GetSubredditFlow(connection), GetSubredditInput, Subreddit),
            (GetSubredditRulesFlow(connection), GetSubredditRulesInput, SubredditRules),
            (SearchSubredditsFlow(connection), SearchSubredditsInput, SubredditPage),
            (ListSubredditsFlow(connection), ListSubredditsInput, SubredditPage),
            (ListPostCommentsFlow(connection), ListPostCommentsInput, CommentPage),
            (ListSubredditPostsFlow(connection), ListSubredditPostsInput, PostPage),
            (SearchPostsFlow(connection), SearchPostsInput, PostPage),
        ]
        registry = dex.Registry([flow for flow, _, _ in flows], allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, input_type, output_type in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"reddit-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert comment_attempts == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
