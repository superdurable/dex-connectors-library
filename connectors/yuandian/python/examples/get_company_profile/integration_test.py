# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client retry test for Yuandian getCompanyProfile."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.yuandian import (
    Client,
    Config,
    Credentials,
    GetCompanyProfileInput,
    GetCompanyProfileOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, GetCompanyProfileFlow


@pytest.mark.asyncio
async def test_get_company_profile_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    response_body = (
        '{"CODE":200,"data":{"企业ID":"sample-id","企业名称":"示例企业有限公司",'
        '"统一社会信用代码":"91110108MA0074PN30","经营状态":"存续","行业":"商务服务业",'
        '"企业类型":"有限责任公司"}}'
    )

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(503) if len(requests) == 1 else httpx.Response(200, text=response_body)

    reference = ConnectionRef("yuandian", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-secret"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider_client = Client(Config(), StaticCredentialProvider({reference: credentials}), http_client)
        connection = new_connection(provider_client, reference)
        flow = GetCompanyProfileFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"yuandian-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, GetCompanyProfileInput(credit_code="91110108MA0074PN30")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(GetCompanyProfileOutput)
                assert output == GetCompanyProfileOutput(
                    name="示例企业有限公司",
                    company_id="sample-id",
                    registration_status="存续",
                    credit_code="91110108MA0074PN30",
                    industry="商务服务业",
                    company_type="有限责任公司",
                )
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
