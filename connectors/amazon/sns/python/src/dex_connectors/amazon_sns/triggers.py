# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Receive signed SNS webhooks with durable Trigger delivery."""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable, Iterable, MutableMapping, Sequence
from dataclasses import dataclass
from typing import Any, Final, TypeAlias

from dex import CodecRegistry, Value, WireKind
from dex_connectors.sdk import (
    ConnectionRef,
    ConnectorConfigurationUI,
    TriggerBindingDefinition,
    TriggerBindingRef,
    TriggerCancellation,
    TriggerConfig,
    TriggerContext,
    TriggerLogger,
    TriggerRunner,
    TriggerTarget,
    new_trigger,
)
from dex_connectors.sdk.projectconfig import (
    LoadedProject,
    TriggerInboxKey,
    decode_trigger_configuration,
    new_durable_trigger_target,
)
from dex_connectors.sdk.webhooktrigger import (
    WebhookEndpoint,
    WebhookEndpointConfig,
    WebhookEndpointRunner,
    WebhookResponse,
)

from ._generated.definitions import CONNECTOR_ID, NOTIFICATION_RECEIVED_TRIGGER_DEFINITION
from ._generated.triggers import (
    decode_notification_received_trigger_configuration,
)
from ._generated.triggers import (
    define_notification_received_trigger_binding as _define_binding,
)
from ._notification_signature import TOPIC_ARN, NotificationVerifier, decode_notification
from .client import Client, Credentials
from .connection import Connection
from .models import NotificationReceivedTriggerConfiguration, SNSNotification

_TRIGGER_NAME: Final = NOTIFICATION_RECEIVED_TRIGGER_DEFINITION.trigger.trigger_name
_ASGIScope: TypeAlias = MutableMapping[str, Any]
_ASGIReceive: TypeAlias = Callable[[], Awaitable[MutableMapping[str, Any]]]
_ASGISend: TypeAlias = Callable[[MutableMapping[str, Any]], Awaitable[None]]


def define_notification_received_trigger_binding(
    *,
    connection_name: str,
    binding_name: str,
    configuration_ui: ConnectorConfigurationUI | dict[str, object] | None = None,
) -> TriggerBindingDefinition:
    """Declare the SNS binding using SDK units or a literal in the Dex graph's wire format."""
    if isinstance(configuration_ui, dict):
        # The graph analyzer reads literal dictionaries; the SDK validates dataclass units.
        names = {"unitId": "unit_id", "jsonPointer": "json_pointer"}
        fields = json.loads(
            json.dumps(configuration_ui),
            object_hook=lambda members: {names.get(key, key): value for key, value in members.items()},
        )
        units = (
            CodecRegistry().resolve(ConnectorConfigurationUI).decode(Value(WireKind.JSON, json.dumps(fields)))
        )
        if not isinstance(units, ConnectorConfigurationUI) or units.to_wire() != configuration_ui:
            raise ValueError("invalid SNS binding ConfigurationUI")
        configuration_ui = units
    return _define_binding(
        connection_name=connection_name, binding_name=binding_name, configuration_ui=configuration_ui
    )


def validate_notification_received_trigger_configuration(
    configuration: NotificationReceivedTriggerConfiguration,
) -> None:
    """Require a complete SNS topic ARN. Binding a source also checks its Region."""
    if not TOPIC_ARN.fullmatch(configuration.topic_arn):
        raise ValueError("notificationReceived topicARN is invalid")


def _connection_client(connection: Connection) -> Client:
    client = connection._client
    if client is None:
        raise ValueError("SNS notificationReceived needs a connection bound to an SNS client")
    return client


class _NotificationEndpoint:
    def __init__(self, client: Client, reference: ConnectionRef) -> None:
        self.active_topics: dict[str, int] = {}
        verifier = NotificationVerifier(client, self.active_topics)
        self.endpoint = WebhookEndpoint[Credentials, SNSNotification](
            WebhookEndpointConfig(
                connector_id=CONNECTOR_ID,
                trigger_name=_TRIGGER_NAME,
                connection=reference,
                credentials=client.credentials,
                maximum_body_bytes=1 << 20,
                verify_request=verifier.verify,
                decode_event=decode_notification,
                clock=client.now,
            )
        )


class _TopicSubscription:
    def __init__(self, state: _NotificationEndpoint, topic_arn: str) -> None:
        self._active = state.active_topics
        self._topic = topic_arn
        self._source = state.endpoint.new_source(lambda event: event.payload.topic_arn == topic_arn)

    async def run(self, context: TriggerContext, target: TriggerTarget[SNSNotification]) -> None:
        self._active[self._topic] = self._active.get(self._topic, 0) + 1
        try:
            await self._source.run(context, target)
        finally:
            self._active[self._topic] -= 1
            if self._active[self._topic] == 0:
                del self._active[self._topic]


def _endpoint_state(connection: Connection) -> _NotificationEndpoint:
    client = _connection_client(connection)
    state = client._notification_endpoints.get(connection.reference)
    if state is None:
        state = _NotificationEndpoint(client, connection.reference)
        client._notification_endpoints[connection.reference] = state
    return state


def notification_received_webhook_endpoint(
    connection: Connection,
) -> WebhookEndpoint[Credentials, SNSNotification]:
    """Return the shared regional endpoint for notifications and signed confirmations."""
    return _endpoint_state(connection).endpoint


def new_notification_received_trigger(
    *,
    connection: Connection,
    binding_name: str,
    configuration: NotificationReceivedTriggerConfiguration,
    target: TriggerTarget[SNSNotification],
    logger: TriggerLogger | None = None,
) -> TriggerRunner:
    """Bind one regional topic. Project runners also persist deliveries for replay."""
    validate_notification_received_trigger_configuration(configuration)
    if configuration.topic_arn.split(":")[3] != _connection_client(connection).region:
        raise ValueError("SNS topic Region must match the connection Region")
    return new_trigger(
        TriggerConfig(
            definition=NOTIFICATION_RECEIVED_TRIGGER_DEFINITION,
            binding=TriggerBindingRef(
                connection.reference, NOTIFICATION_RECEIVED_TRIGGER_DEFINITION.trigger, binding_name
            ),
            source=_TopicSubscription(_endpoint_state(connection), configuration.topic_arn),
            target=target,
            logger=logger,
        )
    )


def _decode_stored_payload(payload_json: str, payload_bytes: bytes) -> SNSNotification:
    value = CodecRegistry().resolve(SNSNotification).decode(Value(WireKind.JSON, payload_json))
    if not isinstance(value, SNSNotification):
        raise ValueError("invalid pending SNS notification")
    return value


@dataclass(frozen=True, slots=True)
class ProjectNotificationReceivedTriggerRoute:
    """One stored binding and its application target."""

    binding_name: str
    """Application binding name stored in Dex project configuration."""
    target: TriggerTarget[SNSNotification]
    """Target receiving verified notifications after durable inbox delivery."""


class NotificationReceivedEndpointRunner:
    """Serve SNS's endpoint and replay each binding's durable inbox."""

    def __init__(self, connection: Connection, runners: Sequence[TriggerRunner]) -> None:
        if not runners:
            raise ValueError("SNS notificationReceived routes are required")
        self._endpoint = notification_received_webhook_endpoint(connection)
        self._runner = WebhookEndpointRunner(self._endpoint, runners)

    async def __call__(self, scope: _ASGIScope, receive: _ASGIReceive, send: _ASGISend) -> None:
        """Serve ASGI HTTP and lifespan scopes."""
        await self._runner(scope, receive, send)

    async def handle_request(
        self,
        method: str,
        url: str,
        headers: Iterable[tuple[str, str]],
        body: bytes,
        cancellation: TriggerCancellation | None = None,
    ) -> WebhookResponse:
        """Verify and persist one complete webhook request before acknowledgment."""
        return await self._runner.handle_request(method, url, headers, body, cancellation)

    async def run(self, context: TriggerContext | None = None) -> None:
        """Replay pending inbox events and then receive new webhooks until cancelled."""
        await self._runner.run(context)

    def running_source_count(self) -> int:
        """Return the number of active binding sources."""
        return self._endpoint.running_source_count()


def new_project_notification_received_endpoint_runner(
    project: LoadedProject,
    connection: Connection,
    routes: Sequence[ProjectNotificationReceivedTriggerRoute],
    logger: TriggerLogger | None = None,
) -> NotificationReceivedEndpointRunner:
    """Load binding filters and persist each event before answering SNS 200."""
    if project is None:
        raise ValueError("SNS notificationReceived runner requires loaded project configuration")
    if not routes:
        raise ValueError("SNS notificationReceived routes are required")
    _connection_client(connection)
    runners: list[TriggerRunner] = []
    names: set[str] = set()
    for route in routes:
        name = route.binding_name.strip()
        if not name or route.target is None or name in names:
            raise ValueError("SNS notificationReceived binding name and target are required and unique")
        names.add(name)
        key = TriggerInboxKey(CONNECTOR_ID, connection.reference.name, _TRIGGER_NAME, name)
        try:
            selected = decode_trigger_configuration(
                project.configuration, key, decode_notification_received_trigger_configuration
            )
            validate_notification_received_trigger_configuration(selected)
        except ValueError as error:
            raise ValueError(f"SNS notificationReceived binding {name!r} configuration: {error}") from error
        target = new_durable_trigger_target(
            project.trigger_inbox(key), route.target, decode_payload=_decode_stored_payload, logger=logger
        )
        runners.append(
            new_notification_received_trigger(
                connection=connection, binding_name=name, configuration=selected, target=target, logger=logger
            )
        )
    return NotificationReceivedEndpointRunner(connection, runners)


__all__ = [
    "NOTIFICATION_RECEIVED_TRIGGER_DEFINITION",
    "SNSNotification",
    "NotificationReceivedTriggerConfiguration",
    "ProjectNotificationReceivedTriggerRoute",
    "NotificationReceivedEndpointRunner",
    "validate_notification_received_trigger_configuration",
    "define_notification_received_trigger_binding",
    "decode_notification_received_trigger_configuration",
    "notification_received_webhook_endpoint",
    "new_notification_received_trigger",
    "new_project_notification_received_endpoint_runner",
]
