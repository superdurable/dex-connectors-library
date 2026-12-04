# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Google Tag Manager Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.google_tag_manager import (
    AccountsPage,
    Client,
    Config,
    Credentials,
    ListAccountsInput,
    ListChildResourcesInput,
    ResourcePathInput,
    TagManagerResource,
    TagManagerResourcesPage,
    new_connection,
)

from .flow import CONNECTION_NAME, AccountsFlow
from .resources import resource_flows


@pytest.mark.asyncio
async def test_accounts_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-tagmanager-token"
        assert request.url.path == "/tagmanager/v2/accounts"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "account": [{"path": "accounts/123456", "name": "Example Account"}],
            },
        )

    reference = ConnectionRef("google-tag-manager", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-tagmanager-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = AccountsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google-tag-manager-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListAccountsInput())
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(AccountsPage).accounts[0].path == "accounts/123456"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_resource_inspection_flows(tmp_path: Path) -> None:
    """Exercise all resource Flows via Dex with successful Go-recorded provider replies."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/google/tag-manager/scenarios.json"
    cases = {
        "TagManager" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] in (case["operation"] + "-found", case["operation"] + "-listed")
        and case["expected"]["branch"] in ("found", "listed")
        and len(case["exchanges"]) == 1
    }
    responses = {case["exchanges"][0]["path"]: case["exchanges"][0] for case in cases.values()}

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-tagmanager-token"
        exchange = responses[request.url.path]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        return httpx.Response(200, content=exchange["body"])

    reference = ConnectionRef("google-tag-manager", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-tagmanager-token"),
        SecretString("synthetic-refresh"),
    )
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows = resource_flows(connection)
        registry = dex.Registry(flows, allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"gtm-python-{uuid4().hex}"
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    if case["expected"]["branch"] == "found":
                        await client.start_flow(
                            flow, flow_id, codecs.resolve(ResourcePathInput).decode(payload)
                        )
                    else:
                        await client.start_flow(
                            flow, flow_id, codecs.resolve(ListChildResourcesInput).decode(payload)
                        )
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    expected = case["expected"]["output"]
                    if case["expected"]["branch"] == "found":
                        actual = codecs.resolve(TagManagerResource).encode(
                            result.single_output(TagManagerResource)
                        )
                    else:
                        actual = codecs.resolve(TagManagerResourcesPage).encode(
                            result.single_output(TagManagerResourcesPage)
                        )
                    assert isinstance(actual.data, str)
                    assert json.loads(actual.data) == expected
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
