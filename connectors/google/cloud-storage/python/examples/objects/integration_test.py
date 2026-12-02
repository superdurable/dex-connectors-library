# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Google Cloud Storage Python Flow."""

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

from dex_connectors.google_cloud_storage import (
    Bucket,
    BucketsPage,
    Client,
    Config,
    CreateBucketInput,
    Credentials,
    DeleteBucketInput,
    DeletedBucket,
    DeletedObject,
    DeleteObjectInput,
    GetBucketInput,
    ListBucketsInput,
    ListObjectsInput,
    Object,
    ObjectsPage,
    UpdateBucketLabelsInput,
    UpdateObjectMetadataInput,
    new_connection,
)

from .flow import CONNECTION_NAME, ObjectsFlow
from .operations import (
    CreateBucketFlow,
    DeleteBucketFlow,
    DeleteObjectFlow,
    GetBucketFlow,
    ListBucketsFlow,
    UpdateBucketLabelsFlow,
    UpdateObjectMetadataFlow,
)


@pytest.mark.asyncio
async def test_objects_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-storage-token"
        assert request.url.path == "/storage/v1/b/example-bucket/o"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={"items": [{"name": "example.txt", "generation": "123"}]},
        )

    reference = ConnectionRef("google-cloud-storage", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-storage-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ObjectsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google-cloud-storage-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListObjectsInput(bucket="example-bucket"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ObjectsPage).objects[0].name == "example.txt"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_storage_resource_flows(tmp_path: Path) -> None:
    """Run every resource Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/google/cloud-storage/scenarios.json"
    operations = {
        "listBuckets": "listed",
        "getBucket": "found",
        "createBucket": "created",
        "updateBucketLabels": "updated",
        "deleteBucket": "deleted",
        "updateObjectMetadata": "updated",
        "deleteObject": "deleted",
    }
    cases = {
        "CloudStorage" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["operation"] in operations
        and case["name"] == case["operation"] + "-" + operations[case["operation"]]
    }
    replies = {
        (case["exchanges"][0]["method"], case["exchanges"][0]["path"]): case["exchanges"][0]
        for case in cases.values()
    }
    create_path = cases["CloudStorageCreateBucketPython"]["exchanges"][0]["path"]
    create_name = cases["CloudStorageCreateBucketPython"]["expected"]["output"]["name"]
    create_sends = create_reads = 0
    stored: dict[str, object] | None = None

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal create_sends, create_reads, stored
        assert request.headers["Authorization"] == "Bearer synthetic-firestore-token"
        if (
            request.method == "GET"
            and request.url.path == "/storage/v1/b/" + create_name
            and stored is not None
        ):
            create_reads += 1
            return httpx.Response(200, json=stored)
        exchange = replies[(request.method, request.url.path)]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        if request.method in ("POST", "PATCH"):
            assert request.headers["Content-Type"] == "application/json"
            submitted = json.loads(request.content)
            if request.method == "POST" and request.url.path == create_path:
                create_sends += 1
                assert submitted["name"] == exchange["requestBody"]["name"]
                assert submitted["location"] == exchange["requestBody"]["location"]
                marker = submitted["labels"]["dex_request_id"]
                assert len(marker) == 32 and all(char in "0123456789abcdef" for char in marker)
                stored = {**submitted, "projectNumber": request.url.params["project"]}
                return httpx.Response(500)
            assert submitted == exchange["requestBody"]
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("google-cloud-storage", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-firestore-token"),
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
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListBucketsFlow(connection), ListBucketsInput, BucketsPage),
            (GetBucketFlow(connection), GetBucketInput, Bucket),
            (CreateBucketFlow(connection), CreateBucketInput, Bucket),
            (UpdateBucketLabelsFlow(connection), UpdateBucketLabelsInput, Bucket),
            (DeleteBucketFlow(connection), DeleteBucketInput, DeletedBucket),
            (UpdateObjectMetadataFlow(connection), UpdateObjectMetadataInput, Object),
            (DeleteObjectFlow(connection), DeleteObjectInput, DeletedObject),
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
                    flow_id = f"google-cloud-storage-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert create_sends == create_reads == 1
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
