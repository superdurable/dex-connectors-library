# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Azure Blob Storage Python Flow."""

import asyncio
import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.microsoft_azure_blob import (
    BlobDeleteResult,
    BlobDownload,
    BlobsPage,
    BlobWriteResult,
    Client,
    Config,
    ContainerDeleteResult,
    ContainerProperties,
    ContainersPage,
    ContainerWriteResult,
    CreateContainerInput,
    Credentials,
    DeleteBlobInput,
    DeleteContainerInput,
    GetBlobInput,
    GetContainerInput,
    ListBlobsInput,
    ListContainersInput,
    PutBlobInput,
    new_connection,
)

from .flow import CONNECTION_NAME, BlobDownloadFlow
from .operations import (
    CreateContainerFlow,
    DeleteBlobFlow,
    DeleteContainerFlow,
    GetContainerFlow,
    ListBlobsFlow,
    ListContainersFlow,
    PutBlobFlow,
)


@pytest.mark.asyncio
async def test_blob_download_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "GET"
        assert request.url.path == "/docs/example.txt"
        assert request.headers["x-ms-version"] == "2023-11-03"
        assert request.headers["Authorization"].startswith("SharedKey exampleacct:")
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            content=b"hello",
            headers={"Content-Type": "text/plain", "ETag": '"0x1"'},
        )

    reference = ConnectionRef("microsoft-azure-blob", CONNECTION_NAME)
    credentials = Credentials(SecretString("c2VjcmV0LXRlc3Qta2V5"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", account_name="exampleacct"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = BlobDownloadFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"azureblob-python-{uuid4().hex}"
                await client.start_flow(
                    flow,
                    flow_id,
                    GetBlobInput(container="docs", blob_name="example.txt"),
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(BlobDownload).data_base64 == "aGVsbG8="
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_azure_blob_operation_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/microsoft/azure-blob/scenarios.json"
    samples = {
        "listContainers": "listContainers-listed",
        "getContainer": "getContainer-found",
        "createContainer": "createContainer-created",
        "deleteContainer": "deleteContainer-deleted",
        "listBlobs": "listBlobs-listed",
        "putBlob": "putBlob-stored",
        "deleteBlob": "deleteBlob-deleted",
    }
    cases = {
        "AzureBlob" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == samples.get(case["operation"])
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    received = []
    create_target = ("PUT", "/docs")
    read_back = ("HEAD", "/docs")
    create_signatures = []
    create_call_ids = []

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path)
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            if target != create_target or header.lower() not in {
                "authorization",
                "x-ms-meta-dex_create_call_id",
            }:
                assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        assert (request.content.decode() if request.content else None) == exchange.get("requestBody")
        received.append(target)
        headers = exchange["headers"].copy()
        if target == create_target:
            create_signatures.append(request.headers["Authorization"])
            create_call_ids.append(request.headers["x-ms-meta-dex_create_call_id"])
            if len(create_call_ids) == 1:
                return httpx.Response(500)
            return httpx.Response(409, headers={"x-ms-error-code": "ContainerAlreadyExists"})
        if target == read_back and create_call_ids:
            headers["x-ms-meta-dex_create_call_id"] = create_call_ids[0]
        return httpx.Response(exchange["status"], headers=headers, content=exchange["body"])

    reference = ConnectionRef("microsoft-azure-blob", CONNECTION_NAME)
    credentials = Credentials(SecretString("c2VjcmV0LXRlc3Qta2V5"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", account_name="exampleacct"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
            now=lambda: datetime(2026, 10, 30, tzinfo=UTC),
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListContainersFlow(connection), ListContainersInput, ContainersPage),
            (GetContainerFlow(connection), GetContainerInput, ContainerProperties),
            (CreateContainerFlow(connection), CreateContainerInput, ContainerWriteResult),
            (DeleteContainerFlow(connection), DeleteContainerInput, ContainerDeleteResult),
            (ListBlobsFlow(connection), ListBlobsInput, BlobsPage),
            (PutBlobFlow(connection), PutBlobInput, BlobWriteResult),
            (DeleteBlobFlow(connection), DeleteBlobInput, BlobDeleteResult),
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
                    flow_id = f"microsoft-azure-blob-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, create_target, read_back])
            assert len(create_call_ids) == 2 and create_call_ids[0] == create_call_ids[1]
            assert len(create_signatures) == 2 and create_signatures[0] == create_signatures[1]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
