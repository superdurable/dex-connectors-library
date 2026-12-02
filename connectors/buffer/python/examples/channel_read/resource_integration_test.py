# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Buffer resource and tracking Flows."""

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

from dex_connectors.buffer import (
    ChannelsList,
    Client,
    Config,
    CreateIdeaInput,
    CreatePostInput,
    CreateScheduledPostInput,
    Credentials,
    DeletePostInput,
    EditPostInput,
    GetPostInput,
    IdeaProfile,
    IdeasPage,
    ListChannelsInput,
    ListIdeasInput,
    ListOrganizationsInput,
    ListPostsInput,
    OrganizationsList,
    PostDeleteResult,
    PostProfile,
    PostsList,
    PublishPostNowInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateIdeaFlow,
    CreatePostFlow,
    CreateScheduledPostFlow,
    DeletePostFlow,
    EditPostFlow,
    GetPostFlow,
    ListChannelsFlow,
    ListIdeasFlow,
    ListOrganizationsFlow,
    ListPostsFlow,
    PublishPostNowFlow,
)


@pytest.mark.asyncio
async def test_buffer_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a creation retry."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/buffer/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "createIdea": "createIdea-success",
        "listIdeas": "listIdeas-success",
        "listOrganizations": "listOrganizations-success",
        "listChannels": "listChannels-success",
        "getPost": "getPost-success",
        "listPosts": "listPosts-success",
        "createPost": "createPost-media",
        "createScheduledPost": "createScheduledPost-media",
        "publishPostNow": "publishPostNow-media",
        "editPost": "editPost-media",
        "deletePost": "deletePost-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {
        request_key(case["exchanges"][0]["requestBody"]): case["exchanges"][0] for case in cases.values()
    }
    received: list[tuple[str, str]] = []
    retry_target = request_key(cases["createIdea"]["exchanges"][0]["requestBody"])

    def answer(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        target = request_key(payload)
        exchange = replies[target]
        assert request.method == "POST"
        assert request.url.path == "/"
        assert payload == exchange["requestBody"]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        received.append(target)
        if target == retry_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("buffer", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("sample-api-key"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (CreateIdeaFlow(connection), CreateIdeaInput, IdeaProfile, "createIdea"),
            (ListIdeasFlow(connection), ListIdeasInput, IdeasPage, "listIdeas"),
            (
                ListOrganizationsFlow(connection),
                ListOrganizationsInput,
                OrganizationsList,
                "listOrganizations",
            ),
            (ListChannelsFlow(connection), ListChannelsInput, ChannelsList, "listChannels"),
            (GetPostFlow(connection), GetPostInput, PostProfile, "getPost"),
            (ListPostsFlow(connection), ListPostsInput, PostsList, "listPosts"),
            (CreatePostFlow(connection), CreatePostInput, PostProfile, "createPost"),
            (
                CreateScheduledPostFlow(connection),
                CreateScheduledPostInput,
                PostProfile,
                "createScheduledPost",
            ),
            (PublishPostNowFlow(connection), PublishPostNowInput, PostProfile, "publishPostNow"),
            (EditPostFlow(connection), EditPostInput, PostProfile, "editPost"),
            (DeletePostFlow(connection), DeletePostInput, PostDeleteResult, "deletePost"),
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
                    flow_id = f"buffer-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, retry_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()


def request_key(body: dict[str, Any]) -> tuple[str, str]:
    return body["query"], body["variables"].get("input", {}).get("mode", "")
