# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify Tianyancha Query retry and persistence across a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.tianyancha import (
    Client,
    Config,
    Credentials,
    GetCompanyProfileInput,
    GetCompanyProfileOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, TianyanchaGetCompanyProfileFlow


@pytest.mark.asyncio
async def test_query_retries_503_and_persists_result(tmp_path: Path) -> None:
    """Commit the typed output after an availability retry."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            content='{"ERROR_CODE":0,"reason":"ok","result":{"id":199557844,"name":"平安银行股份有限公司","regStatus":"存续","creditCode":"91440300192185379H","industry":"货币金融服务","regCapital":"1142489.4787万人民币","companyOrgType":"股份有限公司(上市)"}}',
        )

    reference = ConnectionRef("tianyancha", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-secret"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(), StaticCredentialProvider({reference: credentials}), http_client)
        connection = new_connection(provider, reference)
        flow = TianyanchaGetCompanyProfileFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                flow_id = f"tianyancha-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetCompanyProfileInput(keyword="平安银行股份有限公司"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(GetCompanyProfileOutput) == GetCompanyProfileOutput(
                    name="平安银行股份有限公司",
                    company_id=199557844,
                    registration_status="存续",
                    credit_code="91440300192185379H",
                    industry="货币金融服务",
                    company_type="股份有限公司(上市)",
                    registered_capital="1142489.4787万人民币",
                )
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
