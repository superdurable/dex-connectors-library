# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the NewsAPI Python Flow."""

import asyncio
import json
import os
import subprocess
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.newsapi import ArticlePage, new_project_connection
from examples.publisher_headlines.flow import (
    CONNECTION_NAME,
    PublisherFilters,
    PublisherHeadlinesFlow,
)


@pytest.mark.asyncio
async def test_publisher_headlines(tmp_path: Path) -> None:
    """Verify publisher selection, retry, and empty results across real Dex Steps."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.headers["X-Api-Key"] == "fixture-key"
        if request.url.path == "/v2/top-headlines/sources":
            if request.url.params.get("country") == "de":
                return httpx.Response(200, json={"status": "ok", "sources": []})
            assert dict(request.url.params) == {"language": "en", "category": "technology"}
            if len(requests) == 1:
                return httpx.Response(503)
            return httpx.Response(
                200, json={"status": "ok", "sources": [{"id": "paper-a"}, {"id": "paper-b"}]}
            )
        assert request.url.path == "/v2/top-headlines"
        assert dict(request.url.params) == {"sources": "paper-a,paper-b"}
        if len(requests) == 3:
            return httpx.Response(503)
        return httpx.Response(
            200, json={"status": "ok", "totalResults": 21, "articles": [{"title": "Morning edition"}]}
        )

    config_file = tmp_path / "connections.json"
    config_file.touch(mode=0o600)
    config_file.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "newsapi",
                        "connectionName": CONNECTION_NAME,
                        "provider": "newsapi",
                        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/newsapi/go",
                        "configuration": {"baseUrl": "http://127.0.0.1:12345/v2"},
                        "credentials": {"api_key": "fixture-key"},
                    }
                ],
            }
        )
    )
    project = await load_from_environment({"DEX_CONNECTOR_CONFIG_FILE": str(config_file)})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_project_connection(project, CONNECTION_NAME, http_client)
        flow = PublisherHeadlinesFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"newsapi-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, PublisherFilters(language="en", category="technology"))
                result = await client.wait_for_flow(flow_id, timedelta(seconds=30))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                page = result.single_output(ArticlePage)
                assert page.page == 1 and page.total_results == 21 and page.has_more
                assert [article.title for article in page.articles] == ["Morning edition"]
                assert _stored_page(flow_id, address) == page
                assert len(requests) == 4

                empty_id = f"newsapi-empty-{uuid4().hex}"
                await client.start_flow(flow, empty_id, PublisherFilters(country="de"))
                result = await client.wait_for_flow(empty_id, timedelta(seconds=30))
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ArticlePage) == ArticlePage(page=1)
                assert _stored_page(empty_id, address) == ArticlePage(page=1)
                assert len(requests) == 5
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()


def _stored_page(flow_id: str, address: str) -> ArticlePage:
    state = subprocess.run(
        ["dexcli", "flow", "state", flow_id, "--server", address],
        check=True,
        capture_output=True,
        text=True,
    )
    attributes = json.loads(state.stdout)["attributes"]
    [wire] = [
        attribute["value"] for attribute in attributes if attribute["key"] == "newsapi-publisher-headlines"
    ]
    return dex.CodecRegistry().resolve(ArticlePage).decode(dex.Value(dex.WireKind.JSON, json.dumps(wire)))
