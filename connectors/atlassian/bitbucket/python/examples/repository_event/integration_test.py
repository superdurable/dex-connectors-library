# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Deliver signed Bitbucket webhooks into a real Dex Worker and restart the durable Trigger."""

import asyncio
import hashlib
import hmac
import json
import os
import tempfile
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import SecretString, TriggerCancellation, TriggerContext, TriggerDeliveryAbortedError
from dex_connectors.sdk.projectconfig import TriggerInboxKey, load_from_environment

from dex_connectors.atlassian_bitbucket import new_project_connection

from .flow import BINDING_NAME, CONNECTION_NAME, FLOW_ID_PREFIX, RepositoryEventFlow, RepositoryEventInput
from .receiver import (
    READINESS_PATH,
    WEBHOOK_PATH,
    RepositoryEventWebhookApplication,
    new_repository_event_received_endpoint_runner,
)

SECRET = "inert-bitbucket-" + "webhook-secret"
KEY = TriggerInboxKey("bitbucket", CONNECTION_NAME, "repositoryEventReceived", BINDING_NAME)


def write_connections(directory: Path) -> Path:
    """Write inert local Bitbucket connection and Trigger binding settings."""
    path = directory / "connections.json"
    path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "bitbucket",
                        "connectionName": CONNECTION_NAME,
                        "modulePath": (
                            "github.com/superdurable/dex-connectors-library/connectors/"
                            "atlassian/bitbucket/go"
                        ),
                        "provider": "bitbucket",
                        "configuration": {},
                        "credentials": {"access_token": "inert-oauth-token"},
                    }
                ],
                "triggerBindings": [
                    {
                        "connectorId": "bitbucket",
                        "connectionName": CONNECTION_NAME,
                        "triggerName": "repositoryEventReceived",
                        "bindingName": BINDING_NAME,
                        "configuration": {"eventKeys": ["pullrequest:comment_created"]},
                    }
                ],
            }
        )
    )
    path.chmod(0o600)
    return path


@pytest.mark.asyncio
async def test_signed_event_starts_one_flow_and_redelivery_reuses_it() -> None:
    """A signed delivery starts a Flow; duplicate Bitbucket delivery finds its stable ID."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    with tempfile.TemporaryDirectory(prefix="bitbucket-repository-event-") as directory_name:
        directory = Path(directory_name)
        project = await load_from_environment(
            {"DEX_CONNECTOR_CONFIG_FILE": str(write_connections(directory))}
        )
        connection = new_project_connection(project, CONNECTION_NAME, webhook_secret=SecretString(SECRET))
        flow = RepositoryEventFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(directory / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        cancellation = TriggerCancellation()
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                runner = new_repository_event_received_endpoint_runner(project, connection, client, flow)
                running = asyncio.create_task(runner.run(TriggerContext(cancellation)))
                application = RepositoryEventWebhookApplication(runner)
                async with httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=application), base_url="http://bitbucket.test"
                ) as webhook:

                    async def ready() -> None:
                        while (await webhook.get(READINESS_PATH)).status_code != 200:
                            if running.done():
                                await running
                            await asyncio.sleep(0.05)

                    await asyncio.wait_for(ready(), 15)
                    item_id = uuid4().hex
                    payload = json.dumps(
                        {
                            "repository": {"uuid": "repo-uuid", "full_name": "workspace/demo"},
                            "pullrequest": {"id": 13},
                            "comment": {"id": 9223372036854775807, "content": {"raw": "private"}},
                        }
                    ).encode()
                    signature = hmac.new(SECRET.encode(), payload, hashlib.sha256).hexdigest()
                    headers = {
                        "X-Hub-Signature": "sha256=" + signature,
                        "X-Event-Key": "pullrequest:comment_created",
                        "X-Request-UUID": item_id,
                    }
                    assert (
                        await webhook.post(WEBHOOK_PATH, content=payload + b" ", headers=headers)
                    ).status_code == 400
                    assert (
                        await webhook.post(WEBHOOK_PATH, content=payload, headers=headers)
                    ).status_code == 200
                    flow_id = (
                        FLOW_ID_PREFIX
                        + hashlib.sha256((item_id + ":pullrequest:comment_created").encode()).hexdigest()
                    )

                    async def completed() -> RepositoryEventInput:
                        while True:
                            try:
                                result = await client.wait_for_flow(flow_id, timedelta(seconds=20))
                                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                                return result.single_output(RepositoryEventInput)
                            except dex.FlowNotFoundError:
                                await asyncio.sleep(0.05)

                    recorded = await asyncio.wait_for(completed(), 30)
                    assert recorded.received.comment_id == 9223372036854775807
                    assert recorded.received.pull_request_id == 13
                    assert (
                        await webhook.post(WEBHOOK_PATH, content=payload, headers=headers)
                    ).status_code == 200
                    assert await asyncio.wait_for(completed(), 30) == recorded
                cancellation.cancel()
                with pytest.raises(TriggerDeliveryAbortedError):
                    await running
                assert await project.trigger_inbox(KEY).pending() == ()
        finally:
            cancellation.cancel()
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()
