# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the provider-backed examples across a persisted Dex retry."""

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

import dex_connectors.elastic_elasticsearch as elasticsearch

from .create_document.flow import CreateDocumentFlow
from .create_document.flow import Request as CreateDocumentRequest
from .create_index.flow import CreateIndexFlow
from .create_index.flow import Request as CreateIndexRequest
from .delete_index.flow import DeleteIndexFlow
from .delete_index.flow import Request as DeleteIndexRequest
from .get_document.flow import GetDocumentFlow
from .get_document.flow import Request as GetDocumentRequest
from .get_index.flow import GetIndexFlow
from .get_index.flow import Request as GetIndexRequest
from .list_indices.flow import ListIndicesFlow
from .list_indices.flow import Request as ListIndicesRequest
from .update_document.flow import Request as UpdateDocumentRequest
from .update_document.flow import UpdateDocumentFlow

_RECORDINGS = json.loads(
    (Path(__file__).parents[5] / "conformance/connectors/elastic/elasticsearch/scenarios.json").read_text()
)["scenarios"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("name", "flow_type", "input_type", "output_type"),
    [
        ("createIndex-present", CreateIndexFlow, CreateIndexRequest, elasticsearch.IndexResult),
        ("deleteIndex-absent", DeleteIndexFlow, DeleteIndexRequest, elasticsearch.IndexResult),
        ("getIndex-found", GetIndexFlow, GetIndexRequest, elasticsearch.IndexDetails),
        ("listIndices-found", ListIndicesFlow, ListIndicesRequest, elasticsearch.IndexList),
        (
            "getDocument-found",
            GetDocumentFlow,
            GetDocumentRequest,
            elasticsearch.RetrievedDocument,
        ),
        (
            "createDocument-created",
            CreateDocumentFlow,
            CreateDocumentRequest,
            elasticsearch.IndexedDocument,
        ),
        (
            "updateDocument-updated",
            UpdateDocumentFlow,
            UpdateDocumentRequest,
            elasticsearch.IndexedDocument,
        ),
    ],
)
async def test_provider_step_retries_and_returns_recorded_output(
    name, flow_type, input_type, output_type, tmp_path
):
    scenario = next(item for item in _RECORDINGS if item["name"] == name)
    recorded = scenario["exchanges"][0]
    calls = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.method == recorded["method"] and request.url.path == recorded["path"]
        assert request.headers["Authorization"] == recorded["requestHeaders"]["Authorization"][0]
        assert dict(request.url.params.multi_items()) == {
            k: v[0] for k, v in recorded.get("query", {}).items()
        }
        assert (json.loads(request.content) if request.content else None) == recorded.get("requestBody")
        calls.append(request.content)
        if len(calls) == 1:
            return httpx.Response(503)
        return httpx.Response(recorded["status"], content=recorded["body"].encode())

    ref = ConnectionRef("elasticsearch", "elasticsearch")
    provider = elasticsearch.Client(
        elasticsearch.Config(cluster_url="http://127.0.0.1:12345"),
        StaticCredentialProvider(
            {ref: elasticsearch.Credentials("dex_reader", SecretString("fake-password"))}
        ),
        httpx.AsyncClient(transport=httpx.MockTransport(answer)),
    )
    connection = elasticsearch.new_connection(provider, ref)
    flow = flow_type(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    serving = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = "es-" + uuid4().hex
            codecs = dex.CodecRegistry()
            flow_input = dict(scenario["input"])
            if name in ("createDocument-created", "updateDocument-updated"):
                property_name = "source" if name.startswith("createDocument") else "fields"
                flow_input["title"] = flow_input.pop(property_name)["title"]
            input = codecs.resolve(input_type).decode(dex.Value(dex.WireKind.JSON, json.dumps(flow_input)))
            await client.start_flow(flow, flow_id, input)
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
            assert (
                json.loads(codecs.resolve(output_type).encode(result.single_output(output_type)).data)
                == scenario["expected"]["output"]
            )
            assert len(calls) == 2 and calls[0] == calls[1]
    finally:
        await worker.stop()
        await serving
        cache.close()
        await connection.aclose()
