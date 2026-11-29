# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Receive signed Bitbucket repository webhooks with durable Trigger delivery."""

from __future__ import annotations

import hmac
import json
import re
import weakref
from collections.abc import Awaitable, Callable, Iterable, MutableMapping, Sequence
from dataclasses import dataclass
from functools import partial
from typing import Any, Final, TypeAlias

from dex import CodecRegistry, Value, WireKind
from dex_connectors.sdk import (
    ConnectionRef,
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

from ._generated.definitions import CONNECTOR_ID, REPOSITORY_EVENT_RECEIVED_TRIGGER_DEFINITION
from ._generated.triggers import (
    decode_repository_event_received_trigger_configuration,
    define_repository_event_received_trigger_binding,
)
from .client import Client, Credentials, SecretString
from .connection import Connection
from .models import RepositoryEvent, RepositoryEventReceivedTriggerConfiguration, RepositoryPushChange

_SUPPORTED_EVENTS: Final = (
    "repo:push",
    "repo:fork",
    "repo:updated",
    "repo:commit_comment_created",
    "repo:commit_status_created",
    "repo:commit_status_updated",
    "pullrequest:created",
    "pullrequest:push",
    "pullrequest:updated",
    "pullrequest:fulfilled",
    "pullrequest:rejected",
    "pullrequest:changes_request_created",
    "pullrequest:changes_request_removed",
    "pullrequest:approved",
    "pullrequest:unapproved",
    "pullrequest:comment_created",
    "pullrequest:comment_updated",
    "pullrequest:comment_deleted",
    "pullrequest:comment_resolved",
    "pullrequest:comment_reopened",
    "issue:created",
    "issue:updated",
    "issue:comment_created",
    "pipeline:span_created",
    "project:updated",
    "repo:created",
    "repo:deleted",
    "repo:imported",
    "repo:transfer",
)
_SIGNATURE: Final = re.compile(r"sha256=([0-9a-fA-F]{64})", re.ASCII)
_TRIGGER_NAME: Final = REPOSITORY_EVENT_RECEIVED_TRIGGER_DEFINITION.trigger.trigger_name
_ASGIScope: TypeAlias = MutableMapping[str, Any]
_ASGIReceive: TypeAlias = Callable[[], Awaitable[MutableMapping[str, Any]]]
_ASGISend: TypeAlias = Callable[[MutableMapping[str, Any]], Awaitable[None]]
_ENDPOINTS: weakref.WeakKeyDictionary[
    Client, dict[ConnectionRef, WebhookEndpoint[Credentials, RepositoryEvent]]
] = weakref.WeakKeyDictionary()


def repository_event_keys() -> tuple[str, ...]:
    """Return supported repository webhook names in the Go connector's stable order."""
    return _SUPPORTED_EVENTS


def validate_repository_event_received_trigger_configuration(
    configuration: RepositoryEventReceivedTriggerConfiguration,
) -> None:
    """Require each selected repository event to be supported and listed once."""
    seen: set[str] = set()
    for event in configuration.event_keys:
        if event not in _SUPPORTED_EVENTS:
            raise ValueError(f"Bitbucket webhook event {event!r} is not a supported repository event")
        if event in seen:
            raise ValueError("Bitbucket webhook events list one event twice")
        seen.add(event)


def _connection_client(connection: Connection) -> Client:
    client = getattr(connection, "_client", None)
    if not isinstance(client, Client):
        raise ValueError(
            "Bitbucket repositoryEventReceived requires a connection bound to a Bitbucket Client"
        )
    return client


# Go strings.TrimSpace follows Unicode White_Space, excluding the C0 information separators.
_GO_SPACE = (
    "\t\n\v\f\r \x85\xa0\u1680" + "".join(map(chr, range(0x2000, 0x200B))) + "\u2028\u2029\u202f\u205f\u3000"
)


async def _verify_request(
    secret: SecretString | None,
    request: WebhookRequest,
    credentials: Credentials,
    cancellation: TriggerCancellation,
) -> None:
    key = secret.reveal() if secret is not None else ""
    if not key:
        raise WebhookVerificationUnavailableError()
    match = _SIGNATURE.fullmatch((request.header("X-Hub-Signature") or "").strip(_GO_SPACE))
    if match is None or not hmac.compare_digest(
        bytes.fromhex(match[1]), hmac.digest(key.encode(), request.body, "sha256")
    ):
        raise ValueError("Bitbucket webhook signature is invalid")


class _Members(list[tuple[str, Any]]):
    """Retain field order so repeated objects merge as in the Go webhook decoder."""


_TARGET = {"hash": str}
_REF = {"type": str, "name": str, "target": _TARGET}
_CHANGE = {"old": _REF, "new": _REF}
_MESSAGE = {
    "workspace": {"slug": str},
    "project": {"key": str},
    "issue": {"id": int},
    "repository": {"uuid": str, "full_name": str},
    "pullrequest": {"id": int},
    "comment": {"id": int},
    "push": {"changes": [_CHANGE]},
}


def _project_fields(value: object, schema: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    if value is None:
        return result
    if not isinstance(value, _Members):
        raise ValueError("invalid Bitbucket webhook object")
    for key, field in value:
        key = key.lower().replace("ſ", "s")
        expected = schema.get(key)
        if expected is None:
            continue
        if field is None:
            if key in ("old", "new", "changes"):
                result.pop(key, None)
            continue
        if expected is str and isinstance(field, str):
            result[key] = field
        elif expected is int and type(field) is int and -(1 << 63) <= field < 1 << 63:
            result[key] = field
        elif isinstance(expected, dict):
            result[key] = _project_fields(field, expected, result.get(key, {}))
        elif isinstance(expected, list) and type(field) is list:
            result[key] = [_project_fields(item, expected[0], {}) for item in field]
        else:
            raise ValueError("invalid Bitbucket webhook field")
    return result


def _push_change(change: dict[str, Any]) -> RepositoryPushChange | None:
    fields = {}
    named = False
    for side in ("old", "new"):
        ref = change.get(side, {})
        kind, name = ref.get("type", ""), ref.get("name", "")
        fields[side + "_ref_type"] = kind
        fields[side + "_target_hash"] = ref.get("target", {}).get("hash", "")
        if kind in ("branch", "tag") and name:
            named = True
            fields[side + "_" + kind] = name
    return RepositoryPushChange(**fields) if named else None


def _reject_constant(value: str) -> None:
    raise ValueError("invalid JSON constant")


def _decode_request(request: WebhookRequest) -> TriggerEvent[RepositoryEvent] | None:
    key = (request.header("X-Event-Key") or "").strip(_GO_SPACE)
    if key not in _SUPPORTED_EVENTS:
        return None
    request_id = (request.header("X-Request-UUID") or "").strip(_GO_SPACE)
    if not 8 <= len(request_id.encode()) <= 128 or any(char in " \t\r\n/" for char in request_id):
        raise ValueError("invalid Bitbucket request UUID")
    message = _project_fields(
        json.loads(
            request.body.decode("utf-8", "replace"),
            object_pairs_hook=_Members,
            parse_constant=_reject_constant,
        ),
        _MESSAGE,
        {},
    )
    repository = message.get("repository", {})
    uuid, full_name = repository.get("uuid", ""), repository.get("full_name", "")
    if key != "project:updated" and not (uuid and full_name):
        raise ValueError("missing Bitbucket repository identity")
    changes: tuple[RepositoryPushChange, ...] = ()
    pull_request_id = comment_id = 0
    if key == "repo:push":
        items = message.get("push", {}).get("changes")
        if not items:
            raise ValueError("missing Bitbucket push changes")
        changes = tuple(change for item in items if (change := _push_change(item)) is not None)
        if not changes:
            return None
    elif key.startswith("pullrequest:"):
        pull_request_id = message.get("pullrequest", {}).get("id", 0)
        if pull_request_id <= 0:
            raise ValueError("missing Bitbucket pull request ID")
        if key.startswith("pullrequest:comment_"):
            comment_id = message.get("comment", {}).get("id", 0)
            if comment_id <= 0:
                raise ValueError("missing Bitbucket comment ID")
    event = RepositoryEvent(
        event_key=key,
        repository_uuid=uuid,
        repository_full_name=full_name,
        workspace_slug=message.get("workspace", {}).get("slug", ""),
        project_key=message.get("project", {}).get("key", ""),
        issue_id=message.get("issue", {}).get("id", 0),
        pull_request_id=pull_request_id,
        comment_id=comment_id,
        push_changes=changes,
    )
    return TriggerEvent(request_id + ":" + key, request.received_at, event)


def _decode_stored_payload(payload_json: str, payload_bytes: bytes) -> RepositoryEvent:
    decoded = CodecRegistry().resolve(RepositoryEvent).decode(Value(WireKind.JSON, payload_json))
    if not isinstance(decoded, RepositoryEvent):
        raise ValueError("pending Bitbucket repositoryEventReceived payload is invalid")
    return decoded


def repository_event_received_webhook_endpoint(
    connection: Connection,
) -> WebhookEndpoint[Credentials, RepositoryEvent]:
    """Return one shared ASGI webhook endpoint for a Bitbucket connection.

    Until its binding runs, it answers 503; bad signatures answer 400, oversized bodies 413.
    """
    client = _connection_client(connection)
    endpoints = _ENDPOINTS.setdefault(client, {})
    endpoint = endpoints.get(connection.reference)
    if endpoint is None:
        endpoint = WebhookEndpoint(
            WebhookEndpointConfig(
                connector_id=CONNECTOR_ID,
                trigger_name=_TRIGGER_NAME,
                connection=connection.reference,
                credentials=client.credentials,
                verify_request=partial(_verify_request, client.webhook_secret),
                decode_event=_decode_request,
                maximum_body_bytes=client.max_response_bytes,
            )
        )
        endpoints[connection.reference] = endpoint
    return endpoint


def new_repository_event_received_trigger(
    *,
    connection: Connection,
    binding_name: str,
    target: TriggerTarget[RepositoryEvent],
    configuration: RepositoryEventReceivedTriggerConfiguration | None = None,
    logger: TriggerLogger | None = None,
) -> TriggerRunner:
    """Run one repositoryEventReceived binding; wrap target in a durable inbox for production."""
    if not binding_name.strip() or target is None:
        raise ValueError("Bitbucket repositoryEventReceived binding name and target are required")
    selected = configuration or RepositoryEventReceivedTriggerConfiguration()
    validate_repository_event_received_trigger_configuration(selected)
    endpoint = repository_event_received_webhook_endpoint(connection)
    return new_trigger(
        TriggerConfig(
            definition=REPOSITORY_EVENT_RECEIVED_TRIGGER_DEFINITION,
            binding=TriggerBindingRef(
                connection.reference, REPOSITORY_EVENT_RECEIVED_TRIGGER_DEFINITION.trigger, binding_name
            ),
            source=endpoint.new_source(
                lambda event: not selected.event_keys or event.payload.event_key in selected.event_keys
            ),
            target=target,
            logger=logger,
        )
    )


@dataclass(frozen=True, slots=True)
class ProjectRepositoryEventReceivedTriggerRoute:
    """One stored binding and its application target."""

    binding_name: str
    """Application binding name stored in Dex project configuration."""
    target: TriggerTarget[RepositoryEvent]
    """Target receiving verified repository events after durable inbox delivery."""


class RepositoryEventReceivedEndpointRunner:
    """Serve Bitbucket's endpoint and replay each binding's durable inbox."""

    def __init__(self, connection: Connection, runners: Sequence[TriggerRunner]) -> None:
        if not runners:
            raise ValueError("Bitbucket repositoryEventReceived routes are required")
        self._endpoint = repository_event_received_webhook_endpoint(connection)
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


def new_project_repository_event_received_endpoint_runner(
    project: LoadedProject,
    connection: Connection,
    routes: Sequence[ProjectRepositoryEventReceivedTriggerRoute],
    logger: TriggerLogger | None = None,
) -> RepositoryEventReceivedEndpointRunner:
    """Load binding filters and persist each event before answering Bitbucket 200."""
    if project is None:
        raise ValueError("Bitbucket repositoryEventReceived runner requires loaded project configuration")
    if not routes:
        raise ValueError("Bitbucket repositoryEventReceived routes are required")
    _connection_client(connection)
    runners: list[TriggerRunner] = []
    names: set[str] = set()
    for route in routes:
        name = route.binding_name.strip(_GO_SPACE)
        if not name or route.target is None or name in names:
            raise ValueError(
                "Bitbucket repositoryEventReceived binding name and target are required and unique"
            )
        names.add(name)
        key = TriggerInboxKey(CONNECTOR_ID, connection.reference.name, _TRIGGER_NAME, name)
        try:
            selected = decode_trigger_configuration(
                project.configuration, key, decode_repository_event_received_trigger_configuration
            )
            validate_repository_event_received_trigger_configuration(selected)
        except ValueError as error:
            raise ValueError(
                f"Bitbucket repositoryEventReceived binding {name!r} configuration: {error}"
            ) from error
        target = new_durable_trigger_target(
            project.trigger_inbox(key), route.target, decode_payload=_decode_stored_payload, logger=logger
        )
        runners.append(
            new_repository_event_received_trigger(
                connection=connection, binding_name=name, configuration=selected, target=target, logger=logger
            )
        )
    return RepositoryEventReceivedEndpointRunner(connection, runners)


__all__ = [
    "REPOSITORY_EVENT_RECEIVED_TRIGGER_DEFINITION",
    "RepositoryEvent",
    "RepositoryPushChange",
    "RepositoryEventReceivedTriggerConfiguration",
    "ProjectRepositoryEventReceivedTriggerRoute",
    "RepositoryEventReceivedEndpointRunner",
    "repository_event_keys",
    "validate_repository_event_received_trigger_configuration",
    "define_repository_event_received_trigger_binding",
    "decode_repository_event_received_trigger_configuration",
    "repository_event_received_webhook_endpoint",
    "new_repository_event_received_trigger",
    "new_project_repository_event_received_endpoint_runner",
]
