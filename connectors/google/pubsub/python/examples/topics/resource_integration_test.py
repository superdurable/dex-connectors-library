# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Pub/Sub topic, subscription, and message Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.google_pubsub import (
    AcknowledgedMessages,
    AcknowledgeMessagesInput,
    Client,
    Config,
    CreateSubscriptionInput,
    CreateTopicInput,
    Credentials,
    DeletedSubscription,
    DeletedTopic,
    DeleteSubscriptionInput,
    DeleteTopicInput,
    GetSubscriptionInput,
    GetTopicInput,
    ListSubscriptionsInput,
    PublishedMessage,
    PublishMessageInput,
    PulledMessages,
    PullMessagesInput,
    Subscription,
    SubscriptionsPage,
    Topic,
    UpdateSubscriptionLabelsInput,
    UpdateTopicLabelsInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    AcknowledgeMessagesFlow,
    CreateSubscriptionFlow,
    CreateTopicFlow,
    DeleteSubscriptionFlow,
    DeleteTopicFlow,
    GetSubscriptionFlow,
    GetTopicFlow,
    ListSubscriptionsFlow,
    PublishMessageFlow,
    PullMessagesFlow,
    UpdateSubscriptionLabelsFlow,
    UpdateTopicLabelsFlow,
)


@pytest.mark.asyncio
async def test_pubsub_resource_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including publish retries and resource conflict confirmation."""
    fixture_path = Path(__file__).parents[6] / "conformance/connectors/google/pubsub/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "publishMessage": "publishMessage-success",
        "pullMessages": "pullMessages-success",
        "acknowledgeMessages": "acknowledgeMessages-success",
        "listSubscriptions": "listSubscriptions-listed",
        "getSubscription": "getSubscription-success",
        "createSubscription": "createSubscription-conflict-match",
        "updateSubscriptionLabels": "updateSubscriptionLabels-success",
        "deleteSubscription": "deleteSubscription-success",
        "getTopic": "getTopic-success",
        "createTopic": "createTopic-conflict-match",
        "updateTopicLabels": "updateTopicLabels-success",
        "deleteTopic": "deleteTopic-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    publish_refusal = next(
        case["exchanges"][0] for case in scenarios if case["name"] == "publishMessage-final503"
    )
    publish_refusal = {**publish_refusal, "headers": {}}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("google-pubsub", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {
            reference: Credentials(
                "synthetic-client-id",
                SecretString("synthetic-client-secret"),
                SecretString("test-google-pubsub-token"),
                SecretString("synthetic-refresh-token"),
            )
        }
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (PublishMessageFlow(connection), PublishMessageInput, PublishedMessage, "publishMessage"),
            (PullMessagesFlow(connection), PullMessagesInput, PulledMessages, "pullMessages"),
            (
                AcknowledgeMessagesFlow(connection),
                AcknowledgeMessagesInput,
                AcknowledgedMessages,
                "acknowledgeMessages",
            ),
            (
                ListSubscriptionsFlow(connection),
                ListSubscriptionsInput,
                SubscriptionsPage,
                "listSubscriptions",
            ),
            (GetSubscriptionFlow(connection), GetSubscriptionInput, Subscription, "getSubscription"),
            (CreateSubscriptionFlow(connection), CreateSubscriptionInput, Subscription, "createSubscription"),
            (
                UpdateSubscriptionLabelsFlow(connection),
                UpdateSubscriptionLabelsInput,
                Subscription,
                "updateSubscriptionLabels",
            ),
            (
                DeleteSubscriptionFlow(connection),
                DeleteSubscriptionInput,
                DeletedSubscription,
                "deleteSubscription",
            ),
            (GetTopicFlow(connection), GetTopicInput, Topic, "getTopic"),
            (CreateTopicFlow(connection), CreateTopicInput, Topic, "createTopic"),
            (UpdateTopicLabelsFlow(connection), UpdateTopicLabelsInput, Topic, "updateTopicLabels"),
            (DeleteTopicFlow(connection), DeleteTopicInput, DeletedTopic, "deleteTopic"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as dex_client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, operation in flows:
                    case = cases[operation]
                    if operation == "publishMessage":
                        pending.append(publish_refusal)
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"google-pubsub-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
