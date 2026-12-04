# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the checked-in queue consumer through a real Dex Worker and Client."""

import asyncio
import hashlib
import json
import os
import threading
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.amazon_sqs import (
    Client,
    Config,
    CreateQueueInput,
    Credentials,
    ListQueuesInput,
    QueueAttributes,
    QueueIdentity,
    QueueNameInput,
    QueuePage,
    QueueURLInput,
    ReceivedMessages,
    ReceiveMessagesInput,
    SendMessageInput,
    SentMessage,
    SetQueueAttributeInput,
    new_connection,
    new_project_connection,
)

from .flow import CONNECTION_NAME, QueueConsumerFlow
from .operations import (
    CreateQueueFlow,
    DeleteQueueFlow,
    GetQueueAttributesFlow,
    GetQueueURLFlow,
    ListQueuesFlow,
    SendMessageFlow,
    SetQueueAttributeFlow,
)


@pytest.mark.asyncio
async def test_queue_consumer_receives_and_deletes_through_dex(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Check provider calls and persisted completion across the Worker boundary."""
    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    actions: list[str] = []
    message_body = '{"orderId":"1042","event":"paid"}'

    class SQSHandler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            action = self.headers["X-Amz-Target"]
            actions.append(action)
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if action == "AmazonSQS.ReceiveMessage":
                assert request["QueueUrl"] == queue_url
                response = {
                    "Messages": [
                        {
                            "MessageId": "order-1042",
                            "ReceiptHandle": "receipt-1042",
                            "Body": message_body,
                            "MD5OfBody": hashlib.md5(
                                message_body.encode(), usedforsecurity=False
                            ).hexdigest(),
                            "Attributes": {"ApproximateReceiveCount": "1"},
                        }
                    ]
                }
            elif action == "AmazonSQS.DeleteMessage":
                assert request == {"QueueUrl": queue_url, "ReceiptHandle": "receipt-1042"}
                response = {}
            else:
                self.send_error(400)
                return
            encoded = json.dumps(response).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/x-amz-json-1.0")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def log_message(self, format: str, *args: object) -> None:
            """Keep provider requests and credential headers out of test logs."""

    provider = ThreadingHTTPServer(("127.0.0.1", 0), SQSHandler)
    provider_thread = threading.Thread(target=provider.serve_forever, daemon=True)
    provider_thread.start()
    queue_url = f"http://127.0.0.1:{provider.server_port}/123456789012/orders"
    connections_path = tmp_path / "connections.json"
    connections_path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "amazon-sqs",
                        "connectionName": CONNECTION_NAME,
                        "modulePath": (
                            "github.com/superdurable/dex-connectors-library/connectors/amazon/sqs/go"
                        ),
                        "provider": "amazon-sqs",
                        "configuration": {
                            "region": "eu-west-1",
                            "endpoint": f"http://127.0.0.1:{provider.server_port}",
                            "defaultQueueUrl": queue_url,
                            "receiveWaitSeconds": 1,
                        },
                        "credentials": {
                            "access_key_id": "AKIASQSEXAMPLETEST",
                            "secret_access_key": "inert-test-secret",
                        },
                    }
                ],
                "triggerBindings": [],
            }
        )
    )
    connections_path.chmod(0o600)
    monkeypatch.setenv("DEX_CONNECTOR_CONFIG_FILE", str(connections_path))
    project = None
    connection = None
    cache = None
    worker = None
    worker_task = None
    try:
        project = await load_from_environment()
        connection = new_project_connection(project, CONNECTION_NAME)
        flow = QueueConsumerFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        await worker.wait_pull_registered(timeout=20)
        client_options = dex.ClientOptions(server_address=server_address)
        async with dex.AsyncClient(registry, cache, client_options) as client:
            flow_id = f"amazon-sqs-python-{uuid4().hex}"
            await client.start_flow(flow, flow_id, ReceiveMessagesInput())
            completed = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=20)), 30)
            assert completed.status == dex.FlowStatus.COMPLETED, completed.error_message
            messages = completed.single_output(ReceivedMessages).messages
            assert [message.message_id for message in messages] == ["order-1042"]
    finally:
        if worker is not None:
            await worker.stop()
        if worker_task is not None:
            await worker_task
        if cache is not None:
            cache.close()
        if connection is not None:
            await connection.aclose()
        if project is not None:
            await project.close()
        provider.shutdown()
        provider.server_close()
        provider_thread.join(timeout=5)
    assert actions == ["AmazonSQS.ReceiveMessage", "AmazonSQS.DeleteMessage"]


async def test_sqs_operation_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[6] / "conformance/connectors/amazon/sqs/scenarios.json"
    samples = {
        "sendMessage": "sendMessage-fifo",
        "listQueues": "listQueues-happy",
        "createQueue": "createQueue-happy",
        "getQueueURL": "getQueueURL-happy",
        "getQueueAttributes": "getQueueAttributes-happy",
        "setQueueAttribute": "setQueueAttribute-happy",
        "deleteQueue": "deleteQueue-happy",
    }
    cases = {
        "AmazonSQS" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == samples.get(case["operation"])
    }
    replies = {
        case["exchanges"][0]["requestHeaders"]["X-Amz-Target"][0]: case["exchanges"][0]
        for case in cases.values()
    }
    received = []
    send_ids = []

    def answer(request: httpx.Request) -> httpx.Response:
        action = request.headers["X-Amz-Target"]
        exchange = replies[action]
        assert request.method == exchange["method"] and request.url.path == exchange["path"]
        for header, values in exchange["requestHeaders"].items():
            if action != "AmazonSQS.SendMessage" or header.lower() != "authorization":
                assert request.headers.get_list(header) == values
        body = json.loads(request.content)
        expected = exchange["requestBody"].copy()
        received.append(action)
        if action == "AmazonSQS.SendMessage":
            deduplication_id = body.pop("MessageDeduplicationId")
            assert str(UUID(deduplication_id)) == deduplication_id
            send_ids.append(deduplication_id)
            del expected["MessageDeduplicationId"]
            assert request.headers["Authorization"].startswith(
                "AWS4-HMAC-SHA256 Credential=AKIASQSCONNECTORTEST/"
            )
            assert body == expected
            if len(send_ids) == 1:
                return httpx.Response(503)
        else:
            assert body == expected
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    reference = ConnectionRef("amazon-sqs", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("AKIASQSCONNECTORTEST"),
        SecretString("sqs-connector-test/secret+value"),
        SecretString(""),
    )
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(
                endpoint="http://127.0.0.1:12345",
                region="eu-west-1",
                default_queue_url="http://127.0.0.1:12345/123456789012/orders",
            ),
            StaticCredentialProvider({reference: credentials}),
            http_client,
            now=lambda: datetime(2026, 10, 30, tzinfo=UTC),
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (SendMessageFlow(connection), SendMessageInput, SentMessage),
            (ListQueuesFlow(connection), ListQueuesInput, QueuePage),
            (CreateQueueFlow(connection), CreateQueueInput, QueueIdentity),
            (GetQueueURLFlow(connection), QueueNameInput, QueueIdentity),
            (GetQueueAttributesFlow(connection), QueueURLInput, QueueAttributes),
            (SetQueueAttributeFlow(connection), SetQueueAttributeInput, QueueIdentity),
            (DeleteQueueFlow(connection), QueueURLInput, QueueIdentity),
        ]
        registry = dex.Registry([flow for flow, _, _ in flows], allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, input_type, output_type in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"amazon-sqs-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, "AmazonSQS.SendMessage"])
            assert len(send_ids) == 2 and send_ids[0] == send_ids[1]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
