# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification of the PostHog event capture Flow."""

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

from dex_connectors.posthog import CapturedEvent, Client, Config, Credentials, new_connection
from dex_connectors.posthog.posthogmock import Mock

from .flow import EventCaptureFlow, EventCaptureRequest
from .profile_activity import ProfileActivityFlow, ProfileActivityRequest


@pytest.mark.asyncio
async def test_event_capture_uses_default_mock_with_real_dex(tmp_path: Path) -> None:
    """Run the checked-in Flow through Worker, Client, and Attribute persistence."""
    mock = Mock()
    flow = EventCaptureFlow(mock.connection())
    registry = dex.Registry([flow], allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    worker_task = asyncio.create_task(worker.start())
    try:
        await worker.wait_pull_registered(timeout=15)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            flow_id = f"posthog-python-{uuid4().hex}"
            request = EventCaptureRequest("Signed Up", "member-1", "2026-10-29T00:00:00Z")
            await client.start_flow(flow, flow_id, request)
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
            output = result.single_output(CapturedEvent)
            assert output.accepted and output.event_id
            assert len(mock.capture_event_script.calls()) == 1
    finally:
        await worker.stop()
        await worker_task
        cache.close()


@pytest.mark.asyncio
async def test_profile_activity_reuses_event_identity_after_retry(tmp_path: Path) -> None:
    """Exercise the production mutations, Worker, retry, and persisted activity."""
    events: list[tuple[str, str, str, dict[str, object]]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/i/v0/e/"
        document = json.loads(request.content)
        assert document["token"] == "phc_synthetic"
        assert document["distinct_id"] == "test-person"
        events.append((document["event"], document["uuid"], document["timestamp"], document["properties"]))
        if len(events) == 2:
            return httpx.Response(503)
        return httpx.Response(200, json={"status": "Ok"})

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("posthog", "posthog")
    credentials = StaticCredentialProvider(
        {reference: Credentials(SecretString("phc_synthetic"), SecretString(""))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http_client:
        provider = Client(Config(capture_url="http://127.0.0.1:12345"), credentials, http_client)
        flow = ProfileActivityFlow(new_connection(provider, reference))
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "profile-blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"posthog-python-activity-{uuid4().hex}"
                await client.start_flow(
                    flow,
                    flow_id,
                    ProfileActivityRequest(
                        "test-person",
                        "test-alias",
                        "2026-10-29T01:00:00.123456789+01:00",
                        "trial",
                        "https://example.com/start",
                        "Welcome",
                    ),
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert [event for event, *_ in events] == [
                    "$create_alias",
                    "$identify",
                    "$identify",
                    "$pageview",
                    "$screen",
                ]
                assert [properties for *_, properties in events] == [
                    {"alias": "test-alias"},
                    {"$set": {"plan": "trial"}},
                    {"$set": {"plan": "trial"}},
                    {"$current_url": "https://example.com/start"},
                    {"$screen_name": "Welcome"},
                ]
                assert {timestamp for _, _, timestamp, _ in events} == {"2026-10-29T00:00:00.123456789Z"}
                assert events[1][1] == events[2][1]
                assert len({identity for _, identity, _, _ in events}) == 4
                assert result.single_output(CapturedEvent) == CapturedEvent(events[-1][1], True)
        finally:
            await worker.stop()
            await worker_task
            cache.close()
