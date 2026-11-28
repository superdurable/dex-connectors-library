# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify Stripe Checkout Session webhooks and deliver them through named Dex Trigger bindings."""

import hashlib
import hmac
import json
import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any, Final

import dex
import httpx
from dex_connectors.sdk import (
    TriggerBindingRef,
    TriggerCancellation,
    TriggerConfig,
    TriggerContext,
    TriggerEvent,
    TriggerLogger,
    TriggerRunner,
    TriggerTarget,
    new_trigger,
)
from dex_connectors.sdk.projectconfig import (
    Configuration,
    LoadedProject,
    TriggerInboxKey,
    decode_trigger_configuration,
    new_durable_trigger_target,
)
from dex_connectors.sdk.webhooktrigger import (
    WebhookEndpoint,
    WebhookEndpointConfig,
    WebhookEndpointRunner,
    WebhookRequest,
    WebhookResponse,
    WebhookVerificationUnavailableError,
)

from ._generated.definitions import CHECKOUT_SESSION_UPDATED_TRIGGER_DEFINITION, CONNECTOR_ID
from ._generated.triggers import (
    decode_checkout_session_updated_trigger_configuration,
    define_checkout_session_updated_trigger_binding,
)
from .client import Client, decode_checkout_session
from .connection import Connection, new_project_connection
from .models import CheckoutSessionEvent, CheckoutSessionUpdatedTriggerConfiguration, Credentials

_SUPPORTED_EVENTS: Final = (
    "checkout.session.completed",
    "checkout.session.async_payment_succeeded",
    "checkout.session.async_payment_failed",
    "checkout.session.expired",
)
_TRIGGER_NAME: Final = CHECKOUT_SESSION_UPDATED_TRIGGER_DEFINITION.trigger.trigger_name
_SIGNATURE_HEADER: Final = "Stripe-Signature"
_GO_INTEGER: Final = re.compile(r"[+-]?[0-9]+", re.ASCII)
_SHA256_HEX: Final = re.compile(r"[0-9a-fA-F]{64}", re.ASCII)
# Go's unicode.IsSpace set; str.strip also trims U+001C-U+001F.
_GO_SPACE: Final = "\t\n\v\f\r \x85\xa0                　"
_INT64_MINIMUM: Final = -(2**63)
_INT64_MAXIMUM: Final = 2**63 - 1
_UNIX_EPOCH: Final = datetime(1970, 1, 1, tzinfo=UTC)


class _InvalidSignatureError(ValueError):
    def __init__(self) -> None:
        super().__init__("Stripe-Signature is missing, malformed, stale, or does not match")


def validate_checkout_session_updated_trigger_configuration(
    configuration: CheckoutSessionUpdatedTriggerConfiguration,
) -> None:
    """Require supported, unique Checkout Session event types. Empty accepts all four types."""
    events = configuration.event_types
    if any(event not in _SUPPORTED_EVENTS for event in events) or len(set(events)) != len(events):
        raise ValueError("Stripe eventTypes must contain unique, supported Checkout Session events")


def _accepts_event(
    configuration: CheckoutSessionUpdatedTriggerConfiguration, event: TriggerEvent[CheckoutSessionEvent]
) -> bool:
    return not configuration.event_types or event.payload.type in configuration.event_types


def _verify_signature(
    body: bytes, header: str, signing_key: str, now: datetime, tolerance: timedelta
) -> None:
    """Require a fresh t= and a v1= equal to hex HMAC-SHA256("t.body"); never say which check failed."""
    timestamp_text = ""
    signatures: list[bytes] = []
    for component in header.split(","):
        key, separator, value = component.strip(_GO_SPACE).partition("=")
        if not separator:
            continue
        if key == "t":
            if _GO_INTEGER.fullmatch(value) is None or not _INT64_MINIMUM <= int(value) <= _INT64_MAXIMUM:
                raise _InvalidSignatureError()
            timestamp_text = value
        elif key == "v1" and _SHA256_HEX.fullmatch(value) is not None:
            signatures.append(bytes.fromhex(value))
    if _GO_INTEGER.fullmatch(timestamp_text) is None or not signatures:
        raise _InvalidSignatureError()
    timestamp = int(timestamp_text)
    if timestamp == 0:
        raise _InvalidSignatureError()
    age_microseconds = (now.astimezone(UTC) - _UNIX_EPOCH) // timedelta(
        microseconds=1
    ) - timestamp * 1_000_000
    if abs(age_microseconds) > tolerance // timedelta(microseconds=1):
        raise _InvalidSignatureError()
    expected = hmac.new(signing_key.encode(), str(timestamp).encode() + b"." + body, hashlib.sha256).digest()
    if not any(hmac.compare_digest(signature, expected) for signature in signatures):
        raise _InvalidSignatureError()


async def _verify_request(
    tolerance: timedelta, request: WebhookRequest, credentials: Credentials, cancellation: TriggerCancellation
) -> None:
    # A blank signing key answers 503, so Stripe keeps retrying the delivery.
    signing_key = credentials.webhook_secret.reveal() if credentials.webhook_secret is not None else ""
    if not signing_key:
        raise WebhookVerificationUnavailableError()
    _verify_signature(
        request.body, request.header(_SIGNATURE_HEADER) or "", signing_key, request.received_at, tolerance
    )


def _reject_non_json_number(value: str) -> None:
    raise ValueError("Invalid JSON numeric constant")


def _decode_webhook_request(request: WebhookRequest) -> TriggerEvent[CheckoutSessionEvent] | None:
    envelope = json.loads(request.body, parse_constant=_reject_non_json_number)
    if not isinstance(envelope, dict) or envelope.get("object") != "event":
        raise ValueError("Invalid Stripe event envelope")
    event_id, kind, created = envelope.get("id"), envelope.get("type"), envelope.get("created")
    if (
        not isinstance(event_id, str)
        or not event_id
        or not isinstance(kind, str)
        or not kind
        or type(created) is not int
        or not 0 < created <= _INT64_MAXIMUM
    ):
        raise ValueError("Invalid Stripe event envelope")
    data = envelope.get("data")
    if data is not None and not isinstance(data, dict):
        raise ValueError("Invalid Stripe event data")
    if kind not in _SUPPORTED_EVENTS:
        return None
    if not isinstance(data, dict):
        raise ValueError("Invalid Stripe Checkout Session event data")
    session = decode_checkout_session(json.dumps(data.get("object"), allow_nan=False).encode())
    return TriggerEvent(event_id, datetime.fromtimestamp(created, UTC), CheckoutSessionEvent(kind, session))


def _decode_pending_checkout_session_event(payload_json: str, payload_bytes: bytes) -> CheckoutSessionEvent:
    """Decode a replayed inbox payload that the Go connector or this package wrote."""
    decoded = (
        dex.CodecRegistry().resolve(CheckoutSessionEvent).decode(dex.Value(dex.WireKind.JSON, payload_json))
    )
    if not isinstance(decoded, CheckoutSessionEvent):
        raise ValueError("pending Stripe Checkout Session event is invalid")
    return decoded


def _connection_client(connection: Connection) -> Client:
    client = getattr(connection, "_client", None) if connection is not None else None
    if not isinstance(client, Client):
        raise ValueError(
            "Stripe Triggers require a connection from new_project_connection, "
            "or new_connection with a Client"
        )
    return client


def _webhook_endpoint(
    connection: Connection, logger: TriggerLogger | None = None
) -> WebhookEndpoint[Credentials, CheckoutSessionEvent]:
    """Return the connection's shared endpoint, creating it on its client's first use.

    logger receives the endpoint's delivery records when this call creates it, like Go's WithLogger.
    """
    client = _connection_client(connection)
    reference = connection.reference
    endpoint = client._checkout_session_endpoints.get(reference)
    if endpoint is not None:
        return endpoint
    tolerance = client._webhook_tolerance

    async def verify_request(
        request: WebhookRequest, credentials: Credentials, cancellation: TriggerCancellation
    ) -> None:
        await _verify_request(tolerance, request, credentials, cancellation)

    try:
        endpoint = WebhookEndpoint(
            WebhookEndpointConfig(
                connector_id=CONNECTOR_ID,
                trigger_name=_TRIGGER_NAME,
                connection=reference,
                credentials=client._credentials,
                verify_request=verify_request,
                decode_event=_decode_webhook_request,
                maximum_body_bytes=client.config.webhook_max_body_bytes,
                clock=client._now,
                logger=logger,
            )
        )
    except ValueError as error:
        raise ValueError(f"Stripe webhook endpoint: {error}") from error
    client._checkout_session_endpoints[reference] = endpoint
    return endpoint


def checkout_session_updated_webhook_handler(
    connection: Connection,
) -> WebhookEndpoint[Credentials, CheckoutSessionEvent]:
    """Return the connection's webhook endpoint, an ASGI 3 application, for the Stripe endpoint URL.

    Every ``checkoutSessionUpdated`` Trigger built from this connection feeds from it,
    and it answers 503 while none of them runs, so Stripe retries. Raises
    ValueError for a mock connection, which has no signing key.
    """
    return _webhook_endpoint(connection)


def new_checkout_session_updated_trigger(
    *,
    connection: Connection,
    binding_name: str,
    configuration: CheckoutSessionUpdatedTriggerConfiguration,
    target: TriggerTarget[CheckoutSessionEvent],
    logger: TriggerLogger | None = None,
) -> TriggerRunner:
    """Create one ``checkoutSessionUpdated`` binding's runner on the connection's shared endpoint.

    The runner receives events only while `run` is active, so serve
    `checkout_session_updated_webhook_handler` of the same connection. Events the
    configuration filters out are acknowledged and dropped. Raises ValueError for an
    invalid configuration or a mock connection. Wrap target with
    `new_durable_trigger_target` so an event is recorded before Stripe is
    acknowledged, as `new_project_checkout_session_updated_endpoint_runner` does.
    """
    validate_checkout_session_updated_trigger_configuration(configuration)
    endpoint = _webhook_endpoint(connection, logger)

    def accepts_event(event: TriggerEvent[CheckoutSessionEvent]) -> bool:
        return _accepts_event(configuration, event)

    return new_trigger(
        TriggerConfig(
            definition=CHECKOUT_SESSION_UPDATED_TRIGGER_DEFINITION,
            binding=TriggerBindingRef(
                connection.reference, CHECKOUT_SESSION_UPDATED_TRIGGER_DEFINITION.trigger, binding_name
            ),
            source=endpoint.new_source(accepts_event),
            target=target,
            logger=logger,
        )
    )


@dataclass(frozen=True, slots=True)
class ProjectCheckoutSessionUpdatedTriggerRoute:
    """Bind one stored ``checkoutSessionUpdated`` binding to its application target."""

    binding_name: str
    """The stored Trigger binding name whose configuration filters the events."""
    target: TriggerTarget[CheckoutSessionEvent]
    """Receives the binding's events through its durable project inbox, such as a Dex Flow target."""


_DurableCheckoutSessionTargetFactory = Callable[
    [TriggerInboxKey, TriggerTarget[CheckoutSessionEvent]], TriggerTarget[CheckoutSessionEvent]
]


class CheckoutSessionUpdatedEndpointRunner:
    """Serve one connection's Stripe webhook endpoint while running its bindings.

    It is an ASGI 3 application: mount it at the Stripe endpoint URL and
    serve it with an ASGI server such as uvicorn, whose ``lifespan`` startup runs the
    bindings on the server's event loop and whose shutdown stops them. Until every
    binding runs, verified deliveries answer 503 so Stripe retries them. Close it
    with `aclose` after the server stops; it closes the connection it opened.
    """

    def __init__(
        self,
        endpoint_runner: WebhookEndpointRunner,
        endpoint: WebhookEndpoint[Credentials, CheckoutSessionEvent],
        connection: Connection | None = None,
    ) -> None:
        """Applications construct this runner with `new_project_checkout_session_updated_endpoint_runner`."""
        if endpoint_runner is None or endpoint is None:
            raise ValueError("Stripe checkoutSessionUpdated endpoint runner is required")
        self._endpoint_runner = endpoint_runner
        self._endpoint = endpoint
        self._owned_connection = connection

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        """Serve the ASGI ``http`` and ``lifespan`` scopes."""
        await self._endpoint_runner(scope, receive, send)

    async def handle_request(
        self,
        method: str,
        url: str,
        headers: Iterable[tuple[str, str]],
        body: bytes,
        cancellation: TriggerCancellation | None = None,
    ) -> WebhookResponse:
        """Verify, record, and acknowledge one delivery with its complete raw body, for non-ASGI hosts."""
        return await self._endpoint_runner.handle_request(method, url, headers, body, cancellation)

    async def run(self, context: TriggerContext | None = None) -> None:
        """Replay each binding's durable inbox, then deliver new events until context is cancelled.

        Use it instead of the ASGI ``lifespan`` when the host owns the event loop.
        Raises TriggerDeliveryAbortedError after cancellation, or the first binding's failure.
        """
        await self._endpoint_runner.run(context)

    def running_source_count(self) -> int:
        """Return how many bindings receive events; while it is zero every delivery answers 503."""
        return self._endpoint.running_source_count()

    async def aclose(self) -> None:
        """Close the connection this runner opened, after the bindings stop."""
        if self._owned_connection is not None:
            await self._owned_connection.aclose()


async def new_project_checkout_session_updated_endpoint_runner(
    project: LoadedProject,
    connection_name: str,
    routes: Sequence[ProjectCheckoutSessionUpdatedTriggerRoute],
    http_client: httpx.AsyncClient | None = None,
    logger: TriggerLogger | None = None,
) -> CheckoutSessionUpdatedEndpointRunner:
    """Open connection_name and every route's stored binding, and serve them from one endpoint.

    Each route's target receives events through its binding's durable project inbox,
    which records an event before Stripe receives 200 and replays it after a
    restart. Raises ValueError for empty routes, a blank or repeated binding name, or
    an invalid stored configuration, and ObjectNotFoundError for a binding the
    project does not store. logger receives the endpoint's, bindings', and inboxes'
    records.
    Close the runner with `aclose`.
    """
    if project is None:
        raise ValueError("Stripe checkoutSessionUpdated endpoint requires the loaded project configuration")
    connection = new_project_connection(project, connection_name, http_client)

    def make_durable(
        key: TriggerInboxKey, target: TriggerTarget[CheckoutSessionEvent]
    ) -> TriggerTarget[CheckoutSessionEvent]:
        return new_durable_trigger_target(
            project.trigger_inbox(key),
            target,
            decode_payload=_decode_pending_checkout_session_event,
            logger=logger,
        )

    try:
        endpoint_runner = _new_endpoint_runner(
            connection, project.configuration, routes, make_durable, logger
        )
    except BaseException:
        await connection.aclose()
        raise
    return CheckoutSessionUpdatedEndpointRunner(endpoint_runner, _webhook_endpoint(connection), connection)


def _new_endpoint_runner(
    connection: Connection,
    configuration: Configuration,
    routes: Sequence[ProjectCheckoutSessionUpdatedTriggerRoute],
    make_durable: _DurableCheckoutSessionTargetFactory,
    logger: TriggerLogger | None,
) -> WebhookEndpointRunner:
    if not routes:
        raise ValueError("Stripe checkoutSessionUpdated routes are required")
    endpoint = _webhook_endpoint(connection, logger)
    connection_name = connection.reference.name
    runners: list[TriggerRunner] = []
    binding_names: set[str] = set()
    for route in routes:
        binding_name = (route.binding_name or "").strip(_GO_SPACE)
        if not binding_name or route.target is None:
            raise ValueError("Stripe checkoutSessionUpdated binding name and target are required")
        if binding_name in binding_names:
            raise ValueError(
                f"Stripe checkoutSessionUpdated binding name {json.dumps(binding_name)} is duplicated"
            )
        binding_names.add(binding_name)
        key = TriggerInboxKey(CONNECTOR_ID, connection_name, _TRIGGER_NAME, binding_name)
        try:
            binding_configuration = decode_trigger_configuration(
                configuration, key, decode_checkout_session_updated_trigger_configuration
            )
        except ValueError as error:
            raise ValueError(
                f"Stripe checkoutSessionUpdated binding {json.dumps(binding_name)} configuration: {error}"
            ) from error
        try:
            validate_checkout_session_updated_trigger_configuration(binding_configuration)
        except ValueError as error:
            raise ValueError(f"binding {json.dumps(binding_name)}: {error}") from error
        runners.append(
            new_checkout_session_updated_trigger(
                connection=connection,
                binding_name=binding_name,
                configuration=binding_configuration,
                target=make_durable(key, route.target),
                logger=logger,
            )
        )
    return WebhookEndpointRunner(endpoint, runners)


__all__ = [
    "CHECKOUT_SESSION_UPDATED_TRIGGER_DEFINITION",
    "CheckoutSessionEvent",
    "CheckoutSessionUpdatedEndpointRunner",
    "CheckoutSessionUpdatedTriggerConfiguration",
    "ProjectCheckoutSessionUpdatedTriggerRoute",
    "decode_checkout_session_updated_trigger_configuration",
    "define_checkout_session_updated_trigger_binding",
    "checkout_session_updated_webhook_handler",
    "new_checkout_session_updated_trigger",
    "new_project_checkout_session_updated_endpoint_runner",
    "validate_checkout_session_updated_trigger_configuration",
]
