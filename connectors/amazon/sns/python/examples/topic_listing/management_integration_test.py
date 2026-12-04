# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Amazon SNS topic, publishing, and subscription Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.amazon_sns import (
    Client,
    Config,
    CreateTopicInput,
    Credentials,
    ListSubscriptionsByTopicInput,
    ListSubscriptionsInput,
    PublishedMessage,
    PublishMessageInput,
    SetSubscriptionAttributeInput,
    SetTopicAttributeInput,
    SubscribeEndpointInput,
    SubscriptionARNInput,
    SubscriptionAttributes,
    SubscriptionIdentity,
    SubscriptionPage,
    TopicARNInput,
    TopicAttributes,
    TopicIdentity,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateTopicFlow,
    DeleteTopicFlow,
    GetSubscriptionAttributesFlow,
    GetTopicAttributesFlow,
    ListSubscriptionsByTopicFlow,
    ListSubscriptionsFlow,
    PublishMessageFlow,
    SetSubscriptionAttributeFlow,
    SetTopicAttributeFlow,
    SubscribeEndpointFlow,
    UnsubscribeEndpointFlow,
)


@pytest.mark.asyncio
async def test_amazon_sns_management_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including a retry after an 503 from SNS Publish."""
    fixture_path = Path(__file__).parents[6] / "conformance/connectors/amazon/sns/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "createTopic-success",
        "deleteTopic-success",
        "setTopicAttribute-success",
        "topic-get-found",
        "publishMessage-retry-503-then-acknowledged",
        "sub-create-subscribed",
        "sub-list-topic-page",
        "sub-list-all-page",
        "sub-get-found",
        "sub-set-updated",
        "sub-delete-missing",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        assert sorted(parse_qsl(request.content.decode(), keep_blank_values=True)) == sorted(
            (name, value) for name, values in exchange.get("form", {}).items() for value in values
        )
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("amazon-sns", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {
            reference: Credentials(
                SecretString("AKIASNSCONNECTOR"), SecretString("sns-test-secret"), SecretString("")
            )
        }
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", region="eu-west-1"),
            credentials,
            http_client,
            now=lambda: datetime(2026, 10, 30, tzinfo=UTC),
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (CreateTopicFlow(connection), CreateTopicInput, TopicIdentity, "createTopic"),
            (DeleteTopicFlow(connection), TopicARNInput, TopicIdentity, "deleteTopic"),
            (SetTopicAttributeFlow(connection), SetTopicAttributeInput, TopicIdentity, "setTopicAttribute"),
            (GetTopicAttributesFlow(connection), TopicARNInput, TopicAttributes, "getTopicAttributes"),
            (PublishMessageFlow(connection), PublishMessageInput, PublishedMessage, "publishMessage"),
            (
                SubscribeEndpointFlow(connection),
                SubscribeEndpointInput,
                SubscriptionIdentity,
                "subscribeEndpoint",
            ),
            (
                ListSubscriptionsByTopicFlow(connection),
                ListSubscriptionsByTopicInput,
                SubscriptionPage,
                "listSubscriptionsByTopic",
            ),
            (
                ListSubscriptionsFlow(connection),
                ListSubscriptionsInput,
                SubscriptionPage,
                "listSubscriptions",
            ),
            (
                GetSubscriptionAttributesFlow(connection),
                SubscriptionARNInput,
                SubscriptionAttributes,
                "getSubscriptionAttributes",
            ),
            (
                SetSubscriptionAttributeFlow(connection),
                SetSubscriptionAttributeInput,
                SubscriptionIdentity,
                "setSubscriptionAttribute",
            ),
            (
                UnsubscribeEndpointFlow(connection),
                SubscriptionARNInput,
                SubscriptionIdentity,
                "unsubscribeEndpoint",
            ),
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
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"sns-python-{operation}-{uuid4().hex}"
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
