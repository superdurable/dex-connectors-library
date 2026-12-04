# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Klaviyo Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.klaviyo import (
    Profile,
    ProfilesPage,
    new_project_connection,
)

from .flow import CONNECTION_NAME, PROFILES_PAGE, ProfileDirectoryFlow, ProfileDirectoryRequest


@pytest.mark.asyncio
async def test_profile_directory_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/api/profiles"
        assert request.headers["Authorization"] == "Klaviyo-API-Key pk_test_key"
        params = dict(request.url.params)
        assert params.pop("fields[profile]") == "email"
        assert params.pop("page[size]") == "10"
        assert params.pop("filter") == 'equals(email,"reader@example.invalid")'
        if len(requests) == 1:
            assert not params
            return httpx.Response(503)
        if len(requests) == 3:
            assert params == {"page[cursor]": "second+/="}
            return httpx.Response(200, json={"data": [], "links": {"next": None}})
        assert not params
        return httpx.Response(
            200,
            json={
                "data": [
                    {
                        "type": "profile",
                        "id": "3003",
                        "attributes": {
                            "email": "reader@example.invalid",
                            "phone": "unprojected",
                        },
                    }
                ],
                "links": {"next": "https://other.invalid/profiles?page%5Bcursor%5D=second%2B%2F%3D"},
            },
        )

    config_file = tmp_path / "connections.json"
    config_file.touch(mode=0o600)
    config_file.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "klaviyo",
                        "connectionName": CONNECTION_NAME,
                        "provider": "klaviyo",
                        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/klaviyo/go",
                        "configuration": {"baseUrl": "http://127.0.0.1:12345/api"},
                        "credentials": {"private_api_key": "pk_test_key"},
                    }
                ],
            }
        )
    )
    project = await load_from_environment({"DEX_CONNECTOR_CONFIG_FILE": str(config_file)})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        connection = new_project_connection(project, CONNECTION_NAME, http_client)
        flow = ProfileDirectoryFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"klaviyo-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, ProfileDirectoryRequest(10, email="reader@example.invalid")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                first_page = result.single_output(ProfilesPage)
                assert first_page == ProfilesPage((Profile("3003", "reader@example.invalid"),), "second+/=")
                attributes = await client.get_attributes(flow_id, PROFILES_PAGE)
                assert attributes[PROFILES_PAGE] == first_page
                following_id = f"klaviyo-python-{uuid4().hex}"
                await client.start_flow(
                    flow,
                    following_id,
                    ProfileDirectoryRequest(
                        10,
                        first_page.next_cursor,
                        "reader@example.invalid",
                    ),
                )
                following = await client.wait_for_flow(following_id, timedelta(seconds=25))
                assert following.status == dex.FlowStatus.COMPLETED, following.error_message
                assert following.single_output(ProfilesPage) == ProfilesPage()
                assert len(requests) == 3
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()
