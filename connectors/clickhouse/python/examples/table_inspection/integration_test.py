# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the ClickHouse Python Flow."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.clickhouse import (
    Client,
    Column,
    ColumnsPage,
    Config,
    Credentials,
    DatabasesPage,
    ListColumnsInput,
    ListDatabasesInput,
    ListTablesInput,
    TablesPage,
    new_connection,
)

from .column_inspection import ColumnInspectionFlow
from .database_directory import DatabaseDirectoryFlow
from .flow import CONNECTION_NAME, TableInspectionFlow


@pytest.mark.asyncio
@pytest.mark.parametrize("operation", ["listDatabases", "listTables", "listColumns"])
async def test_metadata_flow_retries_503(tmp_path: Path, operation: str) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/"
        assert request.headers["X-ClickHouse-User"] == "reader"
        assert request.headers["X-ClickHouse-Key"] == "sample-clickhouse-password"
        if operation != "listDatabases":
            assert request.url.params["param_database"] == "analytics"
        if operation == "listColumns":
            assert request.url.params["param_table"] == "events"
        catalog = {"listDatabases": "databases", "listColumns": "columns", "listTables": "tables"}[operation]
        assert f"system.{catalog}" in request.url.params["query"]
        if len(requests) == 1:
            return httpx.Response(503)
        data = (
            [{"name": "analytics"}]
            if operation == "listDatabases"
            else [{"name": "id", "type": "UInt64"}]
            if operation == "listColumns"
            else [{"name": "events"}, {"name": "users"}]
        )
        return httpx.Response(200, json={"data": data, "rows": len(data)})

    reference = ConnectionRef("clickhouse", CONNECTION_NAME)
    credentials = Credentials("reader", SecretString("sample-clickhouse-password"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        if operation == "listDatabases":
            flow, request, expected = (
                DatabaseDirectoryFlow(connection),
                ListDatabasesInput(),
                DatabasesPage(("analytics",), False),
            )
        elif operation == "listColumns":
            flow, request, expected = (
                ColumnInspectionFlow(connection),
                ListColumnsInput("analytics", "events"),
                ColumnsPage("analytics", "events", (Column("id", "UInt64"),), False),
            )
        else:
            flow, request, expected = (
                TableInspectionFlow(connection),
                ListTablesInput("analytics"),
                TablesPage("analytics", ("events", "users"), False),
            )
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"clickhouse-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(type(expected)) == expected
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
