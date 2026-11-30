# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Amazon Lambda Python Flow."""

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

from dex_connectors.amazon_lambda import (
    Client,
    Config,
    Credentials,
    DeleteFunctionInput,
    FunctionDetails,
    FunctionPage,
    FunctionWriteResult,
    GetFunctionInput,
    ListFunctionsInput,
    UpdateFunctionDescriptionInput,
    new_connection,
)

from .delete_function import DeleteFunctionFlow
from .flow import CONNECTION_NAME, FunctionLookupFlow
from .list_functions import ListFunctionsFlow
from .update_function_description import UpdateFunctionDescriptionFlow


@pytest.mark.asyncio
async def test_function_lookup_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        identity = {"FunctionName": "example-function", "FunctionArn": "arn:example"}
        if request.method == "PUT":
            assert request.url.path.endswith("/functions/example-function/configuration")
            assert json.loads(request.content) == {"Description": "Updated via Dex"}
            if sum(r.method == "PUT" for r in requests) == 1:
                return httpx.Response(409, headers={"Retry-After": "1"})
            return httpx.Response(200, json=identity)
        if request.method == "DELETE":
            assert request.url.path.endswith("/functions/example-function")
            return httpx.Response(204)
        if request.url.path.endswith("/functions"):
            assert request.url.params.get("Marker") == "cursor +"
            return httpx.Response(200, json={"Functions": [identity], "NextMarker": "next"})
        assert request.method == "GET"
        assert request.url.path == "/2015-03-31/functions/example-function"
        assert "lambda/aws4_request" in request.headers["Authorization"]
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "Configuration": {
                    "FunctionName": "example-function",
                    "FunctionArn": "arn:aws:lambda:eu-west-1:123456789012:function:example-function",
                }
            },
        )

    reference = ConnectionRef("amazon-lambda", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("AKIALAMBDACONNECTOR"), SecretString("lambda-test-secret"), SecretString("")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", region="eu-west-1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = FunctionLookupFlow(connection)
        listing = ListFunctionsFlow(connection)
        updating = UpdateFunctionDescriptionFlow(connection)
        deleting = DeleteFunctionFlow(connection)
        registry = dex.Registry([flow, listing, updating, deleting], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"lambda-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetFunctionInput(function_name="example-function"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(FunctionDetails).name == "example-function"
                assert len(requests) == 2
                list_id = f"lambda-list-{uuid4().hex}"
                await client.start_flow(listing, list_id, ListFunctionsInput("cursor +", 2))
                page = (await client.wait_for_flow(list_id, timedelta(seconds=30))).single_output(
                    FunctionPage
                )
                assert page.next_marker == "next" and page.functions[0].name == "example-function"
                update_id = f"lambda-update-{uuid4().hex}"
                await client.start_flow(
                    updating, update_id, UpdateFunctionDescriptionInput("example-function", "Updated via Dex")
                )
                updated = (await client.wait_for_flow(update_id, timedelta(seconds=30))).single_output(
                    FunctionDetails
                )
                assert updated.arn == "arn:example"
                delete_id = f"lambda-delete-{uuid4().hex}"
                await client.start_flow(deleting, delete_id, DeleteFunctionInput("example-function"))
                deleted = (await client.wait_for_flow(delete_id, timedelta(seconds=30))).single_output(
                    FunctionWriteResult
                )
                assert deleted.applied
                assert [r.method for r in requests] == ["GET", "GET", "GET", "PUT", "PUT", "DELETE"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
