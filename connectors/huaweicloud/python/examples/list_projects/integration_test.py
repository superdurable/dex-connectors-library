# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify huaweicloud Query delivery across a real Dex Worker and Client."""

import asyncio
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.huaweicloud import (
    Client,
    Config,
    Connection,
    Credentials,
    ListAccessibleProjectsOutput,
    new_connection,
)
from dex_connectors.huaweicloud.huaweicloudmock import Mock
from dex_connectors.huaweicloud.models import AccessibleProject

from .flow import CONNECTION_NAME, ListProjectsFlow, ProjectListRequest


@pytest.mark.asyncio
async def test_list_projects_flow_with_mock(tmp_path: Path) -> None:
    """Persist the manifest mock result through a real Dex Flow."""
    connection = Mock().connection()
    try:
        result = await run_list_projects(connection, tmp_path)
        assert [project.name for project in result.projects] == ["af-south-1", "ap-southeast-1"]
    finally:
        await connection.aclose()


@pytest.mark.asyncio
async def test_project_retry_uses_a_new_token(tmp_path: Path) -> None:
    """Obtain a new domain token after a project outage and persist the filtered result."""
    received_tokens: list[str] = []
    issued_tokens: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v3/auth/tokens":
            token = f"synthetic-token-{len(issued_tokens) + 1}"
            issued_tokens.append(token)
            return httpx.Response(201, headers={"X-Subject-Token": token})
        assert request.url.path == "/v3/auth/projects"
        received_tokens.append(request.headers["X-Auth-Token"])
        if len(received_tokens) == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={"projects": [{"id": "p", "enabled": False, "domain_id": "d"}]})

    key = ConnectionRef("huaweicloud", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("test-account"), SecretString("test-user"), SecretString("test-password")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
        connection = new_connection(Client(Config(), StaticCredentialProvider({key: credentials}), http), key)
        try:
            result = await run_list_projects(connection, tmp_path)
            assert result == ListAccessibleProjectsOutput((AccessibleProject("p", "", False, "d"),))
            assert received_tokens == issued_tokens == ["synthetic-token-1", "synthetic-token-2"]
        finally:
            await connection.aclose()


async def run_list_projects(connection: Connection, tmp_path: Path) -> ListAccessibleProjectsOutput:
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    flow = ListProjectsFlow(connection)
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = f"huaweicloud-python-{uuid4().hex}"
            await client.start_flow(flow, flow_id, ProjectListRequest())
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
            return result.single_output(ListAccessibleProjectsOutput)
    finally:
        await worker.stop()
        await worker_task
        cache.close()
