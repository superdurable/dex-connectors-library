# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Validate SNS signed envelopes before certificate or subscription requests."""

from __future__ import annotations

import base64
import json
import re
import ssl
from datetime import UTC, datetime
from urllib.parse import parse_qs, unquote, urlsplit

import httpx
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from dex_connectors.sdk import TriggerCancellation, TriggerEvent
from dex_connectors.sdk.providerhttp import read_bounded_body
from dex_connectors.sdk.webhooktrigger import WebhookRequest, WebhookVerificationUnavailableError
from OpenSSL import crypto

from ._generated.timestamps import canonical_go_timestamp
from .client import Client
from .models import Credentials, SNSNotification

TOPIC_ARN = re.compile(r"arn:aws(?:-us-gov|-cn)?:sns:([a-z0-9-]+):[0-9]{12}:[A-Za-z0-9_-]{1,256}(?:\.fifo)?")
_CERT_PATH = re.compile(r"/SimpleNotificationService-[a-fA-F0-9]{32}\.pem")
_FIELDS = {
    name.casefold(): name
    for name in (
        "Type",
        "MessageId",
        "TopicArn",
        "Message",
        "Subject",
        "Timestamp",
        "SignatureVersion",
        "Signature",
        "SigningCertURL",
        "SubscribeURL",
        "Token",
    )
}


def _envelope(body: bytes) -> dict[str, str]:
    data = json.loads(body)
    if not isinstance(data, dict):
        raise ValueError("invalid SNS envelope")
    message: dict[str, str] = {}
    for key, value in data.items():
        name = _FIELDS.get(key.casefold())
        if not name:
            continue
        if value is None:
            if name == "Subject":
                message.pop(name, None)
        elif isinstance(value, str):
            message[name] = value
        else:
            raise ValueError("invalid SNS field type")
    kind = message.get("Type")
    if (
        kind not in {"Notification", "SubscriptionConfirmation", "UnsubscribeConfirmation"}
        or not 1 <= len(message.get("MessageId", "").encode()) <= 128
        or not TOPIC_ARN.fullmatch(message.get("TopicArn", ""))
        or not message.get("Message")
        or not message.get("Signature")
        or message.get("SignatureVersion") not in {"1", "2"}
        or (kind != "Notification" and not (message.get("SubscribeURL") and message.get("Token")))
    ):
        raise ValueError("invalid SNS notification")
    _publication_time(message["Timestamp"])
    return message


def _publication_time(value: str) -> tuple[datetime, str]:
    canonical = canonical_go_timestamp(value, "Timestamp")
    instant = datetime.fromisoformat(canonical).astimezone(UTC)
    fraction = re.search(r"\.([0-9]+)", canonical)
    stamp = instant.isoformat(timespec="seconds").split("+")[0]
    return instant, stamp + (fraction[0] if fraction else "") + "Z"


def decode_notification(request: WebhookRequest) -> TriggerEvent[SNSNotification] | None:
    message = _envelope(request.body)
    if message["Type"] != "Notification":
        return None
    instant, published = _publication_time(message["Timestamp"])
    payload = SNSNotification(
        message["MessageId"], message["TopicArn"], message["Message"], published, message.get("Subject", "")
    )
    return TriggerEvent(payload.message_id, instant, payload)


def _regional_url(value: str, region: str, certificate: bool) -> None:
    host = f"sns.{region}.amazonaws.com" + (".cn" if region.startswith("cn-") else "")
    parsed = urlsplit(value)
    if (
        not value.startswith("https://")
        or any(ord(c) < 32 for c in value)
        or (parsed.scheme != "https" or parsed.netloc != host or parsed.fragment)
    ):
        raise ValueError("SNS URL must use the regional HTTPS endpoint")
    if certificate:
        if parsed.query or not _CERT_PATH.fullmatch(unquote(parsed.path)):
            raise ValueError("invalid SNS signing certificate URL")
    elif parsed.path != "/":
        raise ValueError("invalid SNS confirmation URL")


def _canonical_bytes(message: dict[str, str]) -> bytes:
    fields = ["Message", "MessageId"]
    if message["Type"] == "Notification":
        if "Subject" in message:
            fields.append("Subject")
    else:
        fields.append("SubscribeURL")
    fields.append("Timestamp")
    if message["Type"] != "Notification":
        fields.append("Token")
    fields.extend(("TopicArn", "Type"))
    return "".join(name + "\n" + message[name] + "\n" for name in fields).encode()


class NotificationVerifier:
    def __init__(self, client: Client, active_topics: dict[str, int]) -> None:
        self.client = client
        self.active_topics = active_topics

    async def verify(
        self, request: WebhookRequest, credentials: Credentials, cancellation: TriggerCancellation
    ) -> None:
        message = _envelope(request.body)
        topic = message["TopicArn"]
        if topic not in self.active_topics or topic.split(":")[3] != self.client.region:
            raise ValueError("SNS topic has no active regional binding")
        for header, field in (
            ("Topic-Arn", "TopicArn"),
            ("Message-Type", "Type"),
            ("Message-Id", "MessageId"),
        ):
            if request.header("X-Amz-Sns-" + header) != message[field]:
                raise ValueError("SNS headers differ from the signed message")
        url = message["SigningCertURL"]
        _regional_url(url, self.client.region, True)
        try:
            pem = await self._get(url, certificate=True)
            certificate = x509.load_pem_x509_certificate(pem)
            self._verify_trust(certificate)
        except Exception as error:
            raise WebhookVerificationUnavailableError() from error
        key = certificate.public_key()
        if not isinstance(key, rsa.RSAPublicKey):
            raise ValueError("SNS signing key must be RSA")
        signature = base64.b64decode(message["Signature"].replace("\n", "").replace("\r", ""), validate=True)
        algorithm = hashes.SHA256() if message["SignatureVersion"] == "2" else hashes.SHA1()
        key.verify(signature, _canonical_bytes(message), padding.PKCS1v15(), algorithm)
        if message["Type"] == "SubscriptionConfirmation":
            url = message["SubscribeURL"]
            _regional_url(url, self.client.region, False)
            parameters = parse_qs(urlsplit(url).query, keep_blank_values=True)
            for name, expected in (
                ("Action", "ConfirmSubscription"),
                ("TopicArn", topic),
                ("Token", message["Token"]),
            ):
                if parameters.get(name, [""])[0] != expected:
                    raise ValueError("invalid SNS confirmation parameters")
            if cancellation.is_cancelled:
                raise WebhookVerificationUnavailableError()
            try:
                await self._get(url, certificate=False)
            except Exception as error:
                raise WebhookVerificationUnavailableError() from error

    def _verify_trust(self, certificate: x509.Certificate) -> None:
        store = crypto.X509Store()
        paths = ssl.get_default_verify_paths()
        if paths.cafile or paths.capath:
            store.load_locations(paths.cafile, paths.capath)
        else:
            for authority in ssl.create_default_context().get_ca_certs(binary_form=True):
                store.add_cert(crypto.X509.from_cryptography(x509.load_der_x509_certificate(authority)))
        store.set_time(self.client.now())
        crypto.X509StoreContext(store, crypto.X509.from_cryptography(certificate)).verify_certificate()
        names = certificate.subject.get_attributes_for_oid(x509.NameOID.ORGANIZATION_NAME)
        if not any("Amazon" in str(name.value) for name in names):
            raise ValueError("SNS signing certificate organization is invalid")

    async def _get(self, url: str, *, certificate: bool) -> bytes:
        # A webhook GET must never inherit the API client's auth, headers, cookies, or redirect policy.
        response = await self.client.http_client.send(
            httpx.Request("GET", url), stream=True, auth=None, follow_redirects=False
        )
        try:
            if response.status_code != 200:
                raise ValueError("SNS endpoint unavailable")
            if certificate:
                return await read_bounded_body(response, 64 * 1024)
            count = 0
            async for chunk in response.aiter_bytes():
                count += len(chunk)
                if count >= 4096:
                    break
            return b""
        finally:
            await response.aclose()
