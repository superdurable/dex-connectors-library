# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise an installed SNS Worker with test certificates and a real Dex server."""

import asyncio
import base64
import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from dex_connectors.sdk import TriggerCancellation, TriggerContext, TriggerDeliveryAbortedError
from dex_connectors.sdk.projectconfig import TriggerInboxKey, load_from_environment

from dex_connectors.amazon_sns import SNSNotification, new_project_connection

from .flow import BINDING_NAME, CONNECTION_NAME, NotificationFlow
from .receiver import (
    READINESS_PATH,
    WEBHOOK_PATH,
    NotificationWebhookApplication,
    new_notification_received_endpoint_runner,
)

TOPIC = "arn:aws:sns:eu-west-1:123456789012:alerts"
REGIONAL_URL = "https://sns.eu-west-1.amazonaws.com/"
CERTIFICATE_URL = REGIONAL_URL + "SimpleNotificationService-" + "1" * 32 + ".pem"


class SigningAuthority:
    """Issue a temporary local SNS signing certificate and sign messages independently."""

    def __init__(self, directory: Path, monkeypatch: pytest.MonkeyPatch):
        now = datetime.now(UTC)
        root_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        root_name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "SNS integration test root")])

        def certificate(subject, issuer, key, authority_key, is_root):
            return (
                x509.CertificateBuilder()
                .serial_number(x509.random_serial_number())
                .subject_name(subject)
                .issuer_name(issuer)
                .public_key(key.public_key())
                .not_valid_before(now - timedelta(hours=1))
                .not_valid_after(now + timedelta(hours=1))
                .add_extension(x509.BasicConstraints(ca=is_root, path_length=None), critical=True)
                .sign(authority_key, hashes.SHA256())
                .public_bytes(serialization.Encoding.PEM)
            )

        root = directory / "test-ca.pem"
        root.write_bytes(certificate(root_name, root_name, root_key, root_key, True))
        monkeypatch.setenv("SSL_CERT_FILE", str(root))
        subject = x509.Name([x509.NameAttribute(x509.NameOID.ORGANIZATION_NAME, "Amazon SNS test")])
        self.certificate = certificate(subject, root_name, self.key, root_key, False)

    def signed(self, **fields):
        envelope = {
            "MessageId": uuid4().hex,
            "TopicArn": TOPIC,
            "Type": "Notification",
            "Message": "Report ready\n第二行",
            "Timestamp": "2026-01-02T03:04:05.123456789+01:00",
            "SigningCertURL": CERTIFICATE_URL,
            "SignatureVersion": "2",
            **fields,
        }
        names = (
            ["Message", "MessageId", "Subject", "Timestamp", "TopicArn", "Type"]
            if (envelope["Type"] == "Notification")
            else ["Message", "MessageId", "SubscribeURL", "Timestamp", "Token", "TopicArn", "Type"]
        )
        canonical = "".join(f"{name}\n{envelope[name]}\n" for name in names if envelope.get(name) is not None)
        algorithm = hashes.SHA256() if envelope["SignatureVersion"] == "2" else hashes.SHA1()
        envelope["Signature"] = base64.b64encode(
            self.key.sign(canonical.encode(), padding.PKCS1v15(), algorithm)
        ).decode()
        return envelope


def headers(message):
    return {
        "X-Amz-Sns-Message-Id": message["MessageId"],
        "X-Amz-Sns-Message-Type": message["Type"],
        "X-Amz-Sns-Topic-Arn": message["TopicArn"],
    }


async def load_project(directory: Path):
    path = directory / "connections.json"
    path.write_text(
        json.dumps(
            {
                "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
                "connections": [
                    {
                        "connectorId": "amazon-sns",
                        "connectionName": CONNECTION_NAME,
                        "provider": "amazon-sns",
                        "modulePath": (
                            "github.com/superdurable/dex-connectors-library/connectors/amazon/sns/go"
                        ),
                        "configuration": {"region": "eu-west-1"},
                        "credentials": {
                            "access_key_id": "inert-test-id",
                            "secret_access_key": "inert-test-secret",
                        },
                    }
                ],
                "triggerBindings": [
                    {
                        "connectorId": "amazon-sns",
                        "connectionName": CONNECTION_NAME,
                        "triggerName": "notificationReceived",
                        "bindingName": BINDING_NAME,
                        "configuration": {"topicARN": TOPIC},
                    }
                ],
            }
        )
    )
    path.chmod(0o600)
    return await load_from_environment({"DEX_CONNECTOR_CONFIG_FILE": str(path)})


@pytest.mark.asyncio
async def test_signed_subscription_and_redelivery(tmp_path, monkeypatch):
    authority = SigningAuthority(tmp_path, monkeypatch)
    requests = []

    def reply(request):
        requests.append(str(request.url))
        assert not {"authorization", "cookie", "x-amz-security-token"}.intersection(request.headers)
        if str(request.url) == CERTIFICATE_URL:
            return httpx.Response(200, content=authority.certificate)
        assert request.url.params["Action"] == "ConfirmSubscription"
        return httpx.Response(200, content=b"<Confirmed/>")

    project = await load_project(tmp_path)
    async with httpx.AsyncClient(transport=httpx.MockTransport(reply)) as transport:
        connection = new_project_connection(project, CONNECTION_NAME, transport)
        flow = NotificationFlow(connection)
        (binding,) = flow.get_connector_trigger_bindings()
        (unit,) = binding.configuration_ui.units
        assert (unit.unit_id, unit.required, unit.bindings[0].json_pointer) == (
            "topicARNInput",
            True,
            "/topicARN",
        )
        assert "https://console.aws.amazon.com/sns" in unit.description
        registry = dex.Registry([flow], allow_async_handlers=True)
        address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                runner = new_notification_received_endpoint_runner(project, connection, client, flow)
                stop = TriggerCancellation()
                running = asyncio.create_task(runner.run(TriggerContext(stop)))
                try:
                    async with httpx.AsyncClient(
                        transport=httpx.ASGITransport(app=NotificationWebhookApplication(runner)),
                        base_url="http://sns.test",
                    ) as webhook:

                        async def ready():
                            while (await webhook.get(READINESS_PATH)).status_code != 200:
                                if running.done():
                                    await running
                                await asyncio.sleep(0.02)

                        await asyncio.wait_for(ready(), 10)
                        confirmation = authority.signed(
                            Type="SubscriptionConfirmation",
                            Token="inert-confirmation",
                            SubscribeURL=REGIONAL_URL
                            + "?Action=ConfirmSubscription&TopicArn="
                            + TOPIC
                            + "&Token=inert-confirmation",
                        )
                        assert (
                            await webhook.post(WEBHOOK_PATH, json=confirmation, headers=headers(confirmation))
                        ).status_code == 200
                        assert requests == [CERTIFICATE_URL, confirmation["SubscribeURL"]]
                        message = authority.signed(Subject="Ready")
                        for _ in range(2):
                            assert (
                                await webhook.post(WEBHOOK_PATH, json=message, headers=headers(message))
                            ).status_code == 200

                        async def result():
                            while True:
                                try:
                                    return await client.wait_for_flow(
                                        "sns-notification-" + message["MessageId"], timedelta(seconds=20)
                                    )
                                except dex.FlowNotFoundError:
                                    await asyncio.sleep(0.02)

                        completed = await asyncio.wait_for(result(), 30)
                        assert completed.status == dex.FlowStatus.COMPLETED, completed.error_message
                        assert completed.single_output(SNSNotification) == SNSNotification(
                            message["MessageId"],
                            TOPIC,
                            message["Message"],
                            "2026-01-02T02:04:05.123456789Z",
                            "Ready",
                        )
                        key = TriggerInboxKey(
                            "amazon-sns", CONNECTION_NAME, "notificationReceived", BINDING_NAME
                        )

                        async def drained():
                            while await project.trigger_inbox(key).pending():
                                await asyncio.sleep(0.02)

                        await asyncio.wait_for(drained(), 10)
                finally:
                    stop.cancel()
                    with pytest.raises(TriggerDeliveryAbortedError):
                        await running
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
            await project.close()
