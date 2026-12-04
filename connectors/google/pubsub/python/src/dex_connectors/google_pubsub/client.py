# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded PubSub transport with renewable OAuth credential resolution."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import httpx
from dex_connectors.sdk import Call, CredentialProvider, ReauthorizationRequiredError
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials

if TYPE_CHECKING:
    from . import management
    from .operations import ListTopicsOperation


@dataclass(frozen=True, slots=True)
class Exchange:
    """One bounded HTTP response or local failure classification."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    provably_not_sent: bool = False


class Client:
    """Resolve PubSub OAuth credentials per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("PubSub configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("PubSub request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def list_topics(self) -> ListTopicsOperation:
        """Bind the topic page Query."""
        from .operations import ListTopicsOperation

        return ListTopicsOperation(self)

    def publish_message(self) -> management.PublishMessageOperation:
        """Bind the publish message operation."""
        from .management import PublishMessageOperation

        return PublishMessageOperation(self)

    def pull_messages(self) -> management.PullMessagesOperation:
        """Bind the pull messages operation."""
        from .management import PullMessagesOperation

        return PullMessagesOperation(self)

    def acknowledge_messages(self) -> management.AcknowledgeMessagesOperation:
        """Bind the acknowledge messages operation."""
        from .management import AcknowledgeMessagesOperation

        return AcknowledgeMessagesOperation(self)

    def list_subscriptions(self) -> management.ListSubscriptionsOperation:
        """Bind the list subscriptions operation."""
        from .management import ListSubscriptionsOperation

        return ListSubscriptionsOperation(self)

    def get_subscription(self) -> management.GetSubscriptionOperation:
        """Bind the get subscription operation."""
        from .management import GetSubscriptionOperation

        return GetSubscriptionOperation(self)

    def create_subscription(self) -> management.CreateSubscriptionOperation:
        """Bind the create subscription operation."""
        from .management import CreateSubscriptionOperation

        return CreateSubscriptionOperation(self)

    def update_subscription_labels(self) -> management.UpdateSubscriptionLabelsOperation:
        """Bind the update subscription labels operation."""
        from .management import UpdateSubscriptionLabelsOperation

        return UpdateSubscriptionLabelsOperation(self)

    def delete_subscription(self) -> management.DeleteSubscriptionOperation:
        """Bind the delete subscription operation."""
        from .management import DeleteSubscriptionOperation

        return DeleteSubscriptionOperation(self)

    def get_topic(self) -> management.GetTopicOperation:
        """Bind the get topic operation."""
        from .management import GetTopicOperation

        return GetTopicOperation(self)

    def create_topic(self) -> management.CreateTopicOperation:
        """Bind the create topic operation."""
        from .management import CreateTopicOperation

        return CreateTopicOperation(self)

    def update_topic_labels(self) -> management.UpdateTopicLabelsOperation:
        """Bind the update topic labels operation."""
        from .management import UpdateTopicLabelsOperation

        return UpdateTopicLabelsOperation(self)

    def delete_topic(self) -> management.DeleteTopicOperation:
        """Bind the delete topic operation."""
        from .management import DeleteTopicOperation

        return DeleteTopicOperation(self)

    async def aclose(self) -> None:
        """Close the transport after Worker shutdown."""
        await self.http_client.aclose()

    async def get(self, call: Call, path: str) -> Exchange:
        """Send one GET without returning provider error text or tokens."""
        return await self.request(call, "GET", path)

    async def request(
        self, call: Call, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> Exchange:
        """Send a bounded request with dispatch evidence for retries."""
        try:
            credentials = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return Exchange(error="credential", provably_not_sent=True)
        except (ValueError, LookupError, OSError):
            return Exchange(error="refresh", provably_not_sent=True)
        token = credentials.access_token.reveal()
        if not is_header_safe_credential(token):
            return Exchange(error="credential", provably_not_sent=True)
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={"Accept": "application/json", "Authorization": "Bearer " + token},
                json=payload,
            )
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError as error:
            retry_after = (
                parse_retry_after(error.headers.get("Retry-After", ""), datetime.now(UTC))
                if error.headers is not None
                else 0
            )
            return Exchange(
                error.status_code or 0,
                retry_after=retry_after,
                error="request",
                provably_not_sent=error.provably_not_sent,
            )
        except (httpx.HTTPError, ValueError):
            return Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                read_error = ""
            except BodyTooLargeError:
                body, read_error = b"", "too_large"
            except ProviderTransportError:
                body, read_error = b"", "read"
            if token.encode() in body:
                return Exchange(response.status_code, b"", retry_after, "credential")
            return Exchange(response.status_code, body, retry_after, read_error)
        finally:
            await response.aclose()
