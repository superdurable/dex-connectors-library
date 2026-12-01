# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Amazon DynamoDB Python Flow."""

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

from dex_connectors.amazon_dynamodb import (
    Client,
    Config,
    Credentials,
    GetItemInput,
    ItemPage,
    ItemResult,
    ItemWriteResult,
    ScanItemsInput,
    new_connection,
)

from .flow import CONNECTION_NAME, ItemLookupFlow
from .lifecycle import ItemLifecycleFlow, ItemLifecycleRequest, ItemScanFlow


@pytest.mark.asyncio
async def test_item_flows_retry_and_complete(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    targets: list[str] = []
    key = {"pk": {"S": "example"}}

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST" and request.url.path == "/"
        assert "dynamodb/aws4_request" in request.headers["Authorization"]
        target = request.headers["X-Amz-Target"].removeprefix("DynamoDB_20120810.")
        targets.append(target)
        body = json.loads(request.content)
        assert body["TableName"] == "Examples"
        if target == "GetItem":
            return (
                httpx.Response(503) if targets.count(target) == 1 else httpx.Response(200, json={"Item": key})
            )
        if target == "Scan":
            assert body["Limit"] == 1
            if body.get("ExclusiveStartKey") == key:
                return httpx.Response(200, json={"Items": [], "Count": 0})
            return httpx.Response(200, json={"Items": [key], "Count": 1, "LastEvaluatedKey": key})
        if target == "PutItem":
            assert body["Item"] == {**key, "dex_example_status": {"S": "initial"}}
            if targets.count(target) == 1:
                return httpx.Response(503)
        elif target == "UpdateItem":
            assert body["Key"] == key
            assert body["UpdateExpression"] == "SET #a0 = :v0"
            assert body["ExpressionAttributeNames"] == {"#a0": "dex_example_status"}
            assert body["ExpressionAttributeValues"] == {":v0": {"S": "updated"}}
        else:
            assert target == "DeleteItem" and body["Key"] == key
        return httpx.Response(200, json={})

    reference = ConnectionRef("amazon-dynamodb", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("AKIADYNAMOCONNECTOR"), SecretString("dynamodb-test-secret"), SecretString("")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", region="eu-west-1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ItemLookupFlow(connection)
        scan = ItemScanFlow(connection)
        lifecycle = ItemLifecycleFlow(connection)
        registry = dex.Registry([flow, scan, lifecycle], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"dynamodb-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, GetItemInput(table_name="Examples", key={"pk": {"S": "example"}})
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ItemResult).item == {"pk": {"S": "example"}}
                scan_id = f"dynamodb-scan-python-{uuid4().hex}"
                await client.start_flow(scan, scan_id, ScanItemsInput("Examples", 1))
                scan_result = await asyncio.wait_for(client.wait_for_flow(scan_id, timedelta(seconds=25)), 30)
                assert scan_result.status == dex.FlowStatus.COMPLETED, scan_result.error_message
                page = scan_result.single_output(ItemPage)
                assert page.items == (key,)
                assert page.last_evaluated_key == key

                next_id = f"dynamodb-next-page-python-{uuid4().hex}"
                await client.start_flow(scan, next_id, ScanItemsInput("Examples", 1, page.last_evaluated_key))
                next_result = await asyncio.wait_for(client.wait_for_flow(next_id, timedelta(seconds=25)), 30)
                assert next_result.status == dex.FlowStatus.COMPLETED, next_result.error_message
                assert next_result.single_output(ItemPage).last_evaluated_key == {}

                lifecycle_id = f"dynamodb-lifecycle-python-{uuid4().hex}"
                await client.start_flow(
                    lifecycle, lifecycle_id, ItemLifecycleRequest("Examples", "pk", "example")
                )
                lifecycle_result = await asyncio.wait_for(
                    client.wait_for_flow(lifecycle_id, timedelta(seconds=25)), 30
                )
                assert lifecycle_result.status == dex.FlowStatus.COMPLETED, lifecycle_result.error_message
                assert lifecycle_result.single_output(ItemWriteResult).applied
                assert targets == [
                    "GetItem",
                    "GetItem",
                    "Scan",
                    "Scan",
                    "PutItem",
                    "PutItem",
                    "UpdateItem",
                    "DeleteItem",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
