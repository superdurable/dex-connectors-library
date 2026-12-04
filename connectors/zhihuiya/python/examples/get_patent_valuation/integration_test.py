# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client retry test for Zhihuiya getPatentValuation."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.zhihuiya import (
    Client,
    Config,
    Credentials,
    GetPatentValuationInput,
    GetPatentValuationOutput,
    new_connection,
)

from .flow import CONNECTION_NAME, GetPatentValuationFlow


@pytest.mark.asyncio
async def test_get_patent_valuation_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    response_body = (
        '{"data":[{"pn":"JP6012277B2","patent_id":"patent-1","patsnap_patent_valuation":{"pate'
        'nt_value":43000,"patsnap_legal":71,"patsnap_market":18,"patsnap_economy":23,"patsnap_'
        'strategic":71,"patsnap_technology":28}}],"status":true,"error_code":0}'
    )

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "GET"
        assert (
            str(request.url)
            == "https://connect.zhihuiya.com/patent-valuation-data/patent_valuation?patent_number=JP6012277B2"
        )
        assert request.headers["Authorization"] == "Bearer sk-private"
        return httpx.Response(503) if len(requests) == 1 else httpx.Response(200, text=response_body)

    reference = ConnectionRef("zhihuiya", CONNECTION_NAME)
    credentials = Credentials(SecretString("sk-private"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider_client = Client(Config(), StaticCredentialProvider({reference: credentials}), http_client)
        connection = new_connection(provider_client, reference)
        flow = GetPatentValuationFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"zhihuiya-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, GetPatentValuationInput(publication_number="JP6012277B2")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                output = result.single_output(GetPatentValuationOutput)
                assert output == GetPatentValuationOutput(
                    publication_number="JP6012277B2",
                    patent_id="patent-1",
                    patent_value_usd=43000,
                    legal_score=71,
                    market_score=18,
                    economy_score=23,
                    strategic_score=71,
                    technology_score=28,
                )
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
