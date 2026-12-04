# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the BigQuery Python Flow."""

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

from dex_connectors.google_bigquery import (
    Client,
    Config,
    Credentials,
    Dataset,
    DatasetsPage,
    GetDatasetInput,
    GetQueryResultsInput,
    GetTableInput,
    ListDatasetsInput,
    ListTableRowsInput,
    ListTablesInput,
    QueryResultsPage,
    RunReadQueryInput,
    Table,
    TableRowsPage,
    TablesPage,
    new_connection,
)

from .flow import CONNECTION_NAME, DatasetsFlow
from .operations import (
    GetDatasetFlow,
    GetQueryResultsFlow,
    GetTableFlow,
    ListTableRowsFlow,
    ListTablesFlow,
    RunReadQueryFlow,
)


@pytest.mark.asyncio
async def test_datasets_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer synthetic-google-bigquery-token"
        assert request.url.path == "/bigquery/v2/projects/sample-project/datasets"
        assert request.url.params["maxResults"] == "100"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "datasets": [
                    {
                        "datasetReference": {"datasetId": "sample_dataset", "projectId": "sample-project"},
                        "friendlyName": "Sample Dataset",
                    }
                ],
                "nextPageToken": None,
            },
        )

    reference = ConnectionRef("google-bigquery", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-google-bigquery-token"),
        SecretString("synthetic-refresh"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = DatasetsFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"google_bigquery-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListDatasetsInput(project_id="sample-project"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(DatasetsPage).datasets[0].id == "sample_dataset"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_bigquery_read_flows(tmp_path: Path) -> None:
    """Run every new resource Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/google/bigquery/scenarios.json"
    cases = {
        "BigQuery" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"]
        in (case["operation"] + "-found", case["operation"] + "-listed", case["operation"] + "-completed")
    }
    replies = {case["exchanges"][0]["path"]: case["exchanges"][0] for case in cases.values()}
    result_attempts = 0

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal result_attempts
        assert request.headers["Authorization"] == "Bearer synthetic-bigquery-token"
        exchange = replies[request.url.path]
        assert dict(request.url.params) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        assert request.method == exchange["method"]
        if request.method == "POST":
            assert request.headers["Content-Type"] == "application/json"
            assert json.loads(request.content) == exchange["requestBody"]
        if "/queries/" in request.url.path:
            result_attempts += 1
            if result_attempts == 1:
                return httpx.Response(503)
        return httpx.Response(200, content=exchange["body"])

    reference = ConnectionRef("google-bigquery", CONNECTION_NAME)
    credentials = Credentials(
        "synthetic-client",
        SecretString("synthetic-secret"),
        SecretString("synthetic-bigquery-token"),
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
            (GetDatasetFlow(connection), GetDatasetInput, Dataset),
            (ListTablesFlow(connection), ListTablesInput, TablesPage),
            (GetTableFlow(connection), GetTableInput, Table),
            (ListTableRowsFlow(connection), ListTableRowsInput, TableRowsPage),
            (RunReadQueryFlow(connection), RunReadQueryInput, QueryResultsPage),
            (GetQueryResultsFlow(connection), GetQueryResultsInput, QueryResultsPage),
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
                    flow_id = f"google-bigquery-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert result_attempts == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
