# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run S3 bucket, folder, and object operations through a real Dex Worker."""

import asyncio
import json
import os
from collections import deque
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.amazon_s3 import (
    Client,
    Config,
    CopiedObject,
    CopyObjectInput,
    CreateBucketInput,
    CreatedBucket,
    CreatedFolder,
    CreateFolderInput,
    Credentials,
    DeleteBucketInput,
    DeletedBucket,
    DeletedFolder,
    DeletedObject,
    DeleteFolderInput,
    DeleteObjectInput,
    GetObjectBytesInput,
    ListBucketsInput,
    ListBucketsOutput,
    ListFoldersInput,
    ListFoldersOutput,
    ObjectBytes,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CopyObjectFlow,
    CreateBucketFlow,
    CreateFolderFlow,
    DeleteBucketFlow,
    DeleteFolderFlow,
    DeleteObjectFlow,
    GetObjectBytesFlow,
    ListBucketsFlow,
    ListFoldersFlow,
)


@pytest.mark.asyncio
async def test_s3_management_flows(tmp_path: Path) -> None:
    """Verify binary bytes, prefix deletion, and copy read-back through Dex."""
    fixture_path = Path(__file__).parents[6] / "conformance/connectors/amazon/s3/scenarios.json"
    scenarios = {case["name"]: case for case in json.loads(fixture_path.read_text())["scenarios"]}
    pending: deque[dict[str, Any]] = deque()
    copy_marker = ""

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal copy_marker
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        assert request.content.decode() == exchange.get("requestBody", "")
        for name, values in exchange["requestHeaders"].items():
            if name.lower() == "x-amz-meta-dex-idempotency-key":
                copy_marker = request.headers[name]
                assert copy_marker
            elif name.lower() == "authorization" and "x-amz-meta-dex-idempotency-key" in request.headers:
                assert "/eu-west-1/s3/aws4_request" in request.headers[name]
            else:
                assert request.headers.get_list(name) == values
        headers = {**exchange["headers"]}
        if "X-Amz-Meta-Dex-Idempotency-Key" in headers:
            headers["X-Amz-Meta-Dex-Idempotency-Key"] = copy_marker
        return httpx.Response(exchange["status"], headers=headers, content=exchange["body"].encode())

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("amazon-s3", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("AKIAS3CONNECTORTEST1"), SecretString("s3-connector-test/secret+value"), SecretString("")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", default_bucket="acme-reports", region="eu-west-1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
            lambda: datetime(2026, 10, 25, 9, tzinfo=UTC),
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListBucketsFlow(connection), ListBucketsInput, ListBucketsOutput, "bucket-list-listed"),
            (DeleteBucketFlow(connection), DeleteBucketInput, DeletedBucket, "bucket-delete-deleted"),
            (CreateFolderFlow(connection), CreateFolderInput, CreatedFolder, "folder-create-created"),
            (DeleteFolderFlow(connection), DeleteFolderInput, DeletedFolder, "folder-delete-deleted"),
            (ListFoldersFlow(connection), ListFoldersInput, ListFoldersOutput, "folder-list-listed"),
            (GetObjectBytesFlow(connection), GetObjectBytesInput, ObjectBytes, "bytes-binary-with-null"),
            (DeleteObjectFlow(connection), DeleteObjectInput, DeletedObject, "delete-deleted"),
            (CreateBucketFlow(connection), CreateBucketInput, CreatedBucket, "bucket-create-created"),
            (
                CopyObjectFlow(connection),
                CopyObjectInput,
                CopiedObject,
                "copy-readback-after-ambiguous-response",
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
                for flow, input_type, output_type, name in flows:
                    case = scenarios[name]
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"s3-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
