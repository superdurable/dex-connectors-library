# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification of WordPress Python Flows."""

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

from dex_connectors.wordpress import (
    Client,
    Config,
    CreatedPost,
    CreatePageInput,
    CreatePostInput,
    Credentials,
    DeletePageInput,
    DeletePostInput,
    GetPageInput,
    GetPostInput,
    GetUserInput,
    ListPagesInput,
    ListPostsInput,
    ListUsersInput,
    Page,
    PagePage,
    Post,
    PostPage,
    UpdatePageInput,
    UpdatePostInput,
    UpdateUserInput,
    User,
    UserPage,
    new_connection,
)
from dex_connectors.wordpress.wordpressmock import Mock

from .post_creation.flow import CONNECTION_NAME, PostCreationFlow
from .post_list.flow import PostListFlow
from .post_lookup.flow import PostLookupFlow


@pytest.mark.asyncio
async def test_wordpress_flows_use_generated_mocks_with_real_dex(tmp_path: Path) -> None:
    """Run all checked-in operation Flows through Worker, Client, and Attributes."""
    mock = Mock()
    create_flow = PostCreationFlow(mock.connection())
    lookup_flow = PostLookupFlow(mock.connection())
    list_flow = PostListFlow(mock.connection())
    registry = dex.Registry([create_flow, lookup_flow, list_flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            create_id = f"wordpress-python-create-{uuid4().hex}"
            await client.start_flow(
                create_flow, create_id, CreatePostInput("Meridian release", "<p>Draft.</p>", "draft")
            )
            created = await asyncio.wait_for(client.wait_for_flow(create_id, timedelta(seconds=25)), 30)
            assert created.status == dex.FlowStatus.COMPLETED, created.error_message
            assert created.single_output(CreatedPost).id == 43
            assert len(mock.create_post_script.calls()) == 1

            lookup_id = f"wordpress-python-lookup-{uuid4().hex}"
            await client.start_flow(lookup_flow, lookup_id, GetPostInput(42))
            looked_up = await asyncio.wait_for(client.wait_for_flow(lookup_id, timedelta(seconds=25)), 30)
            assert looked_up.status == dex.FlowStatus.COMPLETED, looked_up.error_message
            assert looked_up.single_output(Post).slug == "meridian-release"
            assert len(mock.get_post_script.calls()) == 1

            list_id = f"wordpress-python-list-{uuid4().hex}"
            await client.start_flow(list_flow, list_id, ListPostsInput(1, 20))
            listed = await asyncio.wait_for(client.wait_for_flow(list_id, timedelta(seconds=25)), 30)
            assert listed.status == dex.FlowStatus.COMPLETED, listed.error_message
            assert listed.single_output(PostPage).total == 1
            assert len(mock.list_posts_script.calls()) == 1
    finally:
        await worker.stop()
        await worker_task
        cache.close()


@pytest.mark.asyncio
async def test_wordpress_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a create retry."""
    from .operations import (
        CreatePageFlow,
        DeletePageFlow,
        DeletePostFlow,
        GetPageFlow,
        GetUserFlow,
        ListPagesFlow,
        ListUsersFlow,
        UpdatePageFlow,
        UpdatePostFlow,
        UpdateUserFlow,
    )

    fixture_path = Path(__file__).parents[4] / "conformance/connectors/wordpress/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "updatePost": "updatePost-success",
        "deletePost": "deletePost-success",
        "createPage": "createPage-success",
        "getPage": "getPage-exactID",
        "listPages": "listPages-success",
        "updatePage": "updatePage-success",
        "deletePage": "deletePage-success",
        "getUser": "getUser-success",
        "listUsers": "listUsers-success",
        "updateUser": "updateUser-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    create_target = ("POST", "/wp-json/wp/v2/pages")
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
        if target == create_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("wordpress", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials("editor", SecretString("synthetic test password"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(site_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (UpdatePostFlow(connection), UpdatePostInput, CreatedPost, "updatePost"),
            (DeletePostFlow(connection), DeletePostInput, CreatedPost, "deletePost"),
            (CreatePageFlow(connection), CreatePageInput, Page, "createPage"),
            (GetPageFlow(connection), GetPageInput, Page, "getPage"),
            (ListPagesFlow(connection), ListPagesInput, PagePage, "listPages"),
            (UpdatePageFlow(connection), UpdatePageInput, Page, "updatePage"),
            (DeletePageFlow(connection), DeletePageInput, Page, "deletePage"),
            (GetUserFlow(connection), GetUserInput, User, "getUser"),
            (ListUsersFlow(connection), ListUsersInput, UserPage, "listUsers"),
            (UpdateUserFlow(connection), UpdateUserInput, User, "updateUser"),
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
                    flow_id = f"wordpress-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, create_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
