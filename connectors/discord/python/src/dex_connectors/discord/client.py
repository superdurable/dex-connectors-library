# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded authenticated Discord HTTP client with call-time credentials."""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
from dex_connectors.sdk.providerhttp import (
    MAX_ERROR_BODY_BYTES,
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials

if TYPE_CHECKING:
    from . import management
    from .operations import (
        AddReactionOperation,
        CreateMessageOperation,
        GetChannelOperation,
        ListChannelMessagesOperation,
    )

USER_AGENT = "DiscordBot (https://github.com/superdurable/dex-connectors-library, 0.1.0)"


@dataclass(frozen=True, slots=True)
class ProviderResponse:
    """One Discord response, including its bounded body and size status."""

    status_code: int
    headers: httpx.Headers
    body: bytes
    is_body_too_large: bool = False


@dataclass(frozen=True, slots=True)
class FencedExchange:
    """One fenced Discord send, retaining only status, body, and transport evidence."""

    status_code: int = 0
    headers: httpx.Headers = field(default_factory=httpx.Headers)
    body: bytes = b""
    read_error: str = ""
    """Empty for a complete body; ``request``, ``tooLarge``, or ``read`` otherwise."""
    is_request_sent: bool = True


class Client:
    """Execute Discord operations with fresh credentials on every call.

    The caller owns an injected HTTP client. Close a connector-owned client with ``aclose``.
    """

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Discord configuration and credential source are required")
        endpoint = validate_base_url(config.endpoint or Config().endpoint)
        parsed = httpx.URL(endpoint)
        if parsed.scheme != "https" and not (
            parsed.scheme == "http" and parsed.host in ("localhost", "127.0.0.1")
        ):
            raise ValueError("Discord endpoint must use HTTPS or loopback HTTP")
        if config.max_response_bytes < 0:
            raise ValueError("Discord maxResponseBytes must be positive")
        self.base_url = endpoint.rstrip("/")
        self.max_response_bytes = config.max_response_bytes or Config().max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(25)
        self._owns_client = http_client is None
        self.now = now or (lambda: datetime.now(UTC))

    async def aclose(self) -> None:
        """Close this client's owned HTTP transport."""
        if self._owns_client:
            await self.http_client.aclose()

    def get_channel(self) -> "GetChannelOperation":
        """Return the channel Query bound to this client."""
        from .operations import GetChannelOperation

        return GetChannelOperation(self)

    def list_channel_messages(self) -> "ListChannelMessagesOperation":
        """Return the bounded message-page Query bound to this client."""
        from .operations import ListChannelMessagesOperation

        return ListChannelMessagesOperation(self)

    def create_message(self) -> "CreateMessageOperation":
        """Return the nonce-deduplicated message Mutation."""
        from .operations import CreateMessageOperation

        return CreateMessageOperation(self)

    def add_reaction(self) -> "AddReactionOperation":
        """Return the repeat-safe reaction Mutation."""
        from .operations import AddReactionOperation

        return AddReactionOperation(self)

    def list_guild_members(self) -> "management.ListGuildMembersOperation":
        """Bind the list guild members operation."""
        from .management import ListGuildMembersOperation

        return ListGuildMembersOperation(self)

    def ban_guild_member(self) -> "management.BanGuildMemberOperation":
        """Bind the ban guild member operation."""
        from .management import BanGuildMemberOperation

        return BanGuildMemberOperation(self)

    def kick_guild_member(self) -> "management.KickGuildMemberOperation":
        """Bind the kick guild member operation."""
        from .management import KickGuildMemberOperation

        return KickGuildMemberOperation(self)

    def add_guild_member_role(self) -> "management.AddGuildMemberRoleOperation":
        """Bind the add guild member role operation."""
        from .management import AddGuildMemberRoleOperation

        return AddGuildMemberRoleOperation(self)

    def remove_guild_member_role(self) -> "management.RemoveGuildMemberRoleOperation":
        """Bind the remove guild member role operation."""
        from .management import RemoveGuildMemberRoleOperation

        return RemoveGuildMemberRoleOperation(self)

    def timeout_guild_member(self) -> "management.TimeoutGuildMemberOperation":
        """Bind the timeout guild member operation."""
        from .management import TimeoutGuildMemberOperation

        return TimeoutGuildMemberOperation(self)

    def unban_guild_member(self) -> "management.UnbanGuildMemberOperation":
        """Bind the unban guild member operation."""
        from .management import UnbanGuildMemberOperation

        return UnbanGuildMemberOperation(self)

    def list_guild_channels(self) -> "management.ListGuildChannelsOperation":
        """Bind the list guild channels operation."""
        from .management import ListGuildChannelsOperation

        return ListGuildChannelsOperation(self)

    def create_guild_channel(self) -> "management.CreateGuildChannelOperation":
        """Bind the create guild channel operation."""
        from .management import CreateGuildChannelOperation

        return CreateGuildChannelOperation(self)

    def update_channel(self) -> "management.UpdateChannelOperation":
        """Bind the update channel operation."""
        from .management import UpdateChannelOperation

        return UpdateChannelOperation(self)

    def delete_channel(self) -> "management.DeleteChannelOperation":
        """Bind the delete channel operation."""
        from .management import DeleteChannelOperation

        return DeleteChannelOperation(self)

    def get_message(self) -> "management.GetMessageOperation":
        """Bind the get message operation."""
        from .management import GetMessageOperation

        return GetMessageOperation(self)

    def delete_message(self) -> "management.DeleteMessageOperation":
        """Bind the delete message operation."""
        from .management import DeleteMessageOperation

        return DeleteMessageOperation(self)

    async def resolve_token(self, call: Call, operation: str) -> tuple[str | None, Failure | None, str]:
        """Resolve the current bot token and classify unavailable credentials."""
        try:
            credentials = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return (
                None,
                Failure(
                    FailureKind.AUTHENTICATION,
                    "discord",
                    operation,
                    "the Discord connection must be authorized again",
                ),
                "providerRejected",
            )
        except Exception as error:
            if _is_terminal_credential_error(error):
                return (
                    None,
                    Failure(
                        FailureKind.AUTHENTICATION,
                        "discord",
                        operation,
                        "Discord connection credentials are unavailable or invalid",
                    ),
                    "defect",
                )
            # Nothing reached Discord, so a transient credential failure retries.
            return (
                None,
                Failure(
                    FailureKind.AVAILABILITY,
                    "discord",
                    operation,
                    "Discord connection credentials are temporarily unavailable",
                ),
                "retry",
            )
        if credentials is None or not is_header_safe_credential(credentials.bot_token.reveal()):
            return (
                None,
                Failure(
                    FailureKind.AUTHENTICATION,
                    "discord",
                    operation,
                    "Discord connection credentials are unavailable or invalid",
                ),
                "defect",
            )
        return credentials.bot_token.reveal(), None, ""

    async def request(
        self, call: Call, token: str, method: str, path: str, body: bytes | None = None
    ) -> ProviderResponse:
        """Send one request and read a bounded response without following redirects."""
        headers = {"Accept": "application/json", "Authorization": "Bot " + token, "User-Agent": USER_AGENT}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = self.http_client.build_request(method, self.base_url + path, headers=headers, content=body)
        response, _ = await send_traced(self.http_client, request)
        limit = self.max_response_bytes if 200 <= response.status_code < 300 else MAX_ERROR_BODY_BYTES
        try:
            response_body = await read_bounded_body(response, limit)
            return ProviderResponse(response.status_code, response.headers, response_body)
        except BodyTooLargeError:
            return ProviderResponse(
                response.status_code, response.headers, b"", 200 <= response.status_code < 300
            )
        finally:
            await response.aclose()

    async def send_fenced(self, request: httpx.Request, observed_statuses: list[int]) -> "FencedExchange":
        """Send one built request once, keeping read failures apart from proof of no send.

        ``observed_statuses`` receives the status once headers arrive, before the body is read.
        """
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError as error:
            return FencedExchange(is_request_sent=not error.provably_not_sent, read_error="request")
        observed_statuses.append(response.status_code)
        try:
            limit = self.max_response_bytes if 200 <= response.status_code < 300 else MAX_ERROR_BODY_BYTES
            try:
                body, read_error = await read_bounded_body(response, limit), ""
            except BodyTooLargeError:
                body, read_error = b"", "tooLarge"
            except ProviderTransportError:
                body, read_error = b"", "read"
            return FencedExchange(response.status_code, response.headers, body, read_error)
        finally:
            await response.aclose()

    def receipt(self, call: Call, object_id: str) -> Receipt:
        """Record stable call identity without retaining the secret token."""
        return Receipt(
            call_id=call.id,
            provider="discord",
            observed_at=self.now(),
            idempotency_key=call.idempotency_key,
            provider_object_id=object_id,
        )


def _is_terminal_credential_error(error: BaseException) -> bool:
    """Report a resolve failure no later attempt clears; every other resolve error is transient."""
    # Imported here because the generated connection module imports this client.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error, (ObjectNotFoundError, ConnectionNotSelectedError, CredentialBrokerRejectedError)
    )
