# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify lixinger Query delivery across a real Dex Worker and Client."""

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

from dex_connectors.lixinger import (
    Client,
    Config,
    Credentials,
    ListStockCompaniesInput,
    ListStockCompaniesOutput,
    new_connection,
)
from dex_connectors.lixinger.lixingermock import Mock

from .flow import ListStockCompaniesFlow


@pytest.mark.asyncio
async def test_list_stock_companies_flow_with_mock(tmp_path: Path) -> None:
    """Persist the manifest mock result through a real Dex Flow."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    mock = Mock()
    flow = ListStockCompaniesFlow(mock.connection())
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = f"lixinger-python-{uuid4().hex}"
            await client.start_flow(flow, flow_id, ListStockCompaniesInput(stock_codes=("300750", "600519")))
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
            assert isinstance(result.single_output(ListStockCompaniesOutput), ListStockCompaniesOutput)
    finally:
        await worker.stop()
        await worker_task
        cache.close()
        await mock.connection().aclose()


@pytest.mark.asyncio
async def test_provider_retry_and_credential_reflection(tmp_path: Path) -> None:
    requests: list[list[str]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://open.lixinger.com/api/cn/company"
        body = json.loads(request.content)
        codes = body["stockCodes"]
        assert body["token"] == "private-test-token"
        requests.append(codes)
        if len(requests) == 1:
            return httpx.Response(503)
        name = "Listed company" if codes == ["300750"] else body["token"]
        return httpx.Response(
            200, json={"code": 1, "data": [{"stockCode": codes[0], "name": name, "exchange": "sz"}]}
        )

    reference = ConnectionRef("lixinger", "lixinger")
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("private-test-token"))})
    connection = new_connection(
        Client(Config(), credentials, httpx.AsyncClient(transport=httpx.MockTransport(answer))), reference
    )
    flow = ListStockCompaniesFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    serving = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            for code in ("300750", "600519"):
                flow_id = "lixinger-provider-" + uuid4().hex
                await client.start_flow(flow, flow_id, ListStockCompaniesInput(stock_codes=(code,)))
                result = await client.wait_for_flow(flow_id, timedelta(seconds=30))
                if code == "300750":
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    companies = result.single_output(ListStockCompaniesOutput).companies
                    assert [(company.stock_code, company.name) for company in companies] == [
                        (code, "Listed company")
                    ]
                else:
                    assert result.status == dex.FlowStatus.FAILED
                    assert result.error_message is not None
                    assert "defect" in result.error_message
                    assert "private-test-token" not in result.error_message
        assert requests == [["300750"], ["300750"], ["600519"]]
    finally:
        await worker.stop()
        await serving
        cache.close()
        await connection.aclose()
