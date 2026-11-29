# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-verified SNS verification decisions and check regional Trigger bindings."""

import asyncio
import json
from datetime import datetime, timedelta
from pathlib import Path

import httpx
import pytest
from cryptography.exceptions import InvalidSignature
from dex_connectors.sdk import (
    ConnectionRef,
    SecretString,
    StaticCredentialProvider,
    TriggerCancellation,
    TriggerContext,
    TriggerDeliveryAbortedError,
)
from dex_connectors.sdk.webhooktrigger import WebhookRequest, WebhookVerificationUnavailableError

from dex_connectors.amazon_sns import (
    Client,
    Config,
    Credentials,
    NotificationReceivedTriggerConfiguration,
    new_connection,
    new_notification_received_trigger,
    notification_received_webhook_endpoint,
)
from dex_connectors.amazon_sns._notification_signature import NotificationVerifier, decode_notification

FIXTURE = json.loads((Path(__file__).parents[2] / "go/testdata/notification_signatures.json").read_text())
REFERENCE = ConnectionRef("amazon-sns", "amazon-sns")
CREDENTIALS = Credentials(SecretString("inert-id"), SecretString("inert-secret"), SecretString(""))


@pytest.mark.parametrize("case", FIXTURE["cases"], ids=lambda case: case["name"])
async def test_signed_cases(case, tmp_path, monkeypatch):
    message = FIXTURE["messages"][case["message"]] | case.get("fields", {})
    headers = {
        "X-Amz-Sns-Topic-Arn": message["TopicArn"],
        "X-Amz-Sns-Message-Id": message["MessageId"],
        "X-Amz-Sns-Message-Type": message["Type"],
    } | case.get("headers", {})
    now = datetime.fromisoformat(FIXTURE["verifiedAt"])
    if case.get("expired"):
        now += timedelta(hours=48)
    if not case.get("untrusted"):
        root = tmp_path / "root.pem"
        root.write_text(FIXTURE["rootPEM"] + FIXTURE["alternateRootPEM"])
        monkeypatch.setenv("SSL_CERT_FILE", str(root))
    calls = []

    def send(request):
        assert request.method == "GET"
        assert not {"authorization", "cookie", "x-amz-security-token"}.intersection(request.headers)
        if str(request.url) == message["SigningCertURL"]:
            calls.append("certificate")
            body = {**FIXTURE["alternateCertificates"], "oversized": "x" * 65537, "invalid": "invalid"}.get(
                case.get("certificateBody"), FIXTURE["certificatePEM"]
            )
            return httpx.Response(
                case.get("certificateStatus", 200),
                headers={"Location": "https://example.invalid/redirect"},
                text=body,
            )
        assert str(request.url) == message["SubscribeURL"]
        calls.append("confirmation")
        return httpx.Response(case.get("confirmationStatus", 200))

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(send),
        follow_redirects=True,
        auth=("private", "test"),
        cookies={"session": "private"},
    ) as transport:
        client = Client(
            Config("", region=case.get("region", "eu-west-1")),
            StaticCredentialProvider({REFERENCE: CREDENTIALS}),
            transport,
            now=lambda: now,
        )
        verifier = NotificationVerifier(client, {} if case.get("inactive") else {message["TopicArn"]: 1})
        request = WebhookRequest(
            "/", tuple((k.lower(), v) for k, v in headers.items()), json.dumps(message).encode(), now
        )
        try:
            await verifier.verify(request, CREDENTIALS, TriggerCancellation())
            status = 200
        except WebhookVerificationUnavailableError:
            status = 503
        except (ValueError, KeyError):
            status = 400
        except InvalidSignature:
            status = 400
        assert status == case["status"]
        assert calls == case["requests"]
        if status == 200:
            event = decode_notification(request)
            if case["outcome"] == "ignored":
                assert event is None
            else:
                assert event is not None
                assert event.id == event.payload.message_id == message["MessageId"]
                assert event.payload.topic_arn == message["TopicArn"]
                assert event.payload.message == message["Message"]
                assert event.payload.subject == message.get("Subject", "")
                assert event.payload.published_at == "2026-01-02T02:04:05.123456789Z"


class RecordingTarget:
    def __init__(self):
        self.events = []

    async def handle_trigger(self, context, event):
        self.events.append(event.id)


async def test_shared_topic_deactivation_and_limits(tmp_path, monkeypatch):
    root = tmp_path / "root.pem"
    root.write_text(FIXTURE["rootPEM"] + FIXTURE["alternateRootPEM"])
    monkeypatch.setenv("SSL_CERT_FILE", str(root))
    message = FIXTURE["messages"]["notice"]
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, text=FIXTURE["certificatePEM"]))
    ) as transport:
        client = Client(
            Config("", region="eu-west-1"),
            StaticCredentialProvider({REFERENCE: CREDENTIALS}),
            transport,
            now=lambda: datetime.fromisoformat(FIXTURE["verifiedAt"]),
        )
        connection = new_connection(client, REFERENCE)
        endpoint = notification_received_webhook_endpoint(connection)
        target = RecordingTarget()

        def trigger(topic, name):
            return new_notification_received_trigger(
                connection=connection,
                binding_name=name,
                configuration=NotificationReceivedTriggerConfiguration(topic),
                target=target,
            )

        for invalid in ["", "not-an-arn", message["TopicArn"].replace("eu-west-1", "eu-west-2")]:
            with pytest.raises(ValueError):
                trigger(invalid, "invalid")
        cancellations = [TriggerCancellation(), TriggerCancellation()]
        runners = [trigger(message["TopicArn"], name) for name in ("first", "second")]
        tasks = [
            asyncio.create_task(runner.run(TriggerContext(stop)))
            for runner, stop in zip(runners, cancellations, strict=True)
        ]
        headers = [
            ("X-Amz-Sns-Topic-Arn", message["TopicArn"]),
            ("X-Amz-Sns-Message-Id", message["MessageId"]),
            ("X-Amz-Sns-Message-Type", message["Type"]),
        ]

        async def post():
            return (await endpoint.handle_request("POST", "/", headers, json.dumps(message).encode())).status

        try:

            async def ready():
                while endpoint.running_source_count() != 2:
                    await asyncio.sleep(0)

            await asyncio.wait_for(ready(), 5)
            assert (await endpoint.handle_request("POST", "/", headers, bytes((1 << 20) + 1))).status == 413
            assert await post() == 200
            cancellations[0].cancel()
            with pytest.raises(TriggerDeliveryAbortedError):
                await tasks[0]
            # The remaining binding verifies the topic. The SDK holds acknowledgements until both can record.
            assert await post() == 503
            cancellations[0] = TriggerCancellation()
            tasks[0] = asyncio.create_task(runners[0].run(TriggerContext(cancellations[0])))
            await asyncio.wait_for(ready(), 5)
            assert await post() == 200

            async def delivered():
                while len(target.events) < 4:
                    await asyncio.sleep(0)

            await asyncio.wait_for(delivered(), 5)
        finally:
            for stop in cancellations:
                stop.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
        assert await post() == 400
        assert target.events == [message["MessageId"]] * 4
