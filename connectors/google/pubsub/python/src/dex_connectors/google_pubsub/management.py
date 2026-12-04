# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Manage Pub/Sub resources and deliver messages with the connector retry contract."""

from __future__ import annotations

import base64
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions
from .client import Client, Exchange
from .models import (
    AcknowledgedMessages,
    AcknowledgeMessagesInput,
    CreateSubscriptionInput,
    CreateTopicInput,
    DeletedSubscription,
    DeletedTopic,
    DeleteSubscriptionInput,
    DeleteTopicInput,
    GetSubscriptionInput,
    GetTopicInput,
    ListSubscriptionsInput,
    PublishedMessage,
    PublishMessageInput,
    PulledMessage,
    PulledMessages,
    PullMessagesInput,
    ReceivedMessage,
    Subscription,
    SubscriptionsPage,
    Topic,
    UpdateSubscriptionLabelsInput,
    UpdateTopicLabelsInput,
)
from .operations import _document, _valid_project_id

_Output = TypeVar("_Output")
_topic_pattern = re.compile(
    r"projects/[A-Za-z0-9][A-Za-z0-9:._~-]{0,255}/topics/[A-Za-z][A-Za-z0-9._~+%-]{2,254}"
)
_subscription_pattern = re.compile(
    r"projects/[A-Za-z0-9][A-Za-z0-9:._~-]{0,255}/subscriptions/[A-Za-z][A-Za-z0-9._~+%-]{2,254}"
)


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Pub/Sub client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Pub/Sub client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the stable call ID as the logical key."""
        return IdempotencyKey(call_id)


class GetTopicOperation(_Query):
    """Read a topic by resource name."""

    _definition = definitions.GET_TOPIC_DEFINITION

    async def invoke(self, call: Call, input: GetTopicInput) -> QueryAttempt[Topic]:
        """Fetch the topic and its optional labels."""
        if not _topic_pattern.fullmatch(input.name):
            return _query_branch("defect", Topic(), FailureKind.VALIDATION)
        exchange = await self.client.get(call, "/v1/" + input.name)
        return _query_result(
            exchange, Topic(), "found", lambda body: _topic(body, input.name), allow_not_found=True
        )


class GetSubscriptionOperation(_Query):
    """Read a pull subscription by resource name."""

    _definition = definitions.GET_SUBSCRIPTION_DEFINITION

    async def invoke(self, call: Call, input: GetSubscriptionInput) -> QueryAttempt[Subscription]:
        """Fetch the subscription and its settings."""
        if not _subscription_pattern.fullmatch(input.name):
            return _query_branch("defect", Subscription(), FailureKind.VALIDATION)
        exchange = await self.client.get(call, "/v1/" + input.name)
        return _query_result(
            exchange,
            Subscription(),
            "found",
            lambda body: _subscription(body, input.name),
            allow_not_found=True,
        )


class ListSubscriptionsOperation(_Query):
    """Read one page of pull subscriptions."""

    _definition = definitions.LIST_SUBSCRIPTIONS_DEFINITION

    async def invoke(self, call: Call, input: ListSubscriptionsInput) -> QueryAttempt[SubscriptionsPage]:
        """Return the page and the next provider cursor."""
        if (
            not _valid_project_id(input.project_id)
            or not 0 <= input.page_size <= 100
            or len(input.page_token.encode()) > 2048
        ):
            return _query_branch("defect", SubscriptionsPage(), FailureKind.VALIDATION)
        parameters: dict[str, str] = {}
        if input.page_size:
            parameters["pageSize"] = str(input.page_size)
        if input.page_token:
            parameters["pageToken"] = input.page_token
        path = "/v1/projects/" + input.project_id + "/subscriptions"
        if parameters:
            path += "?" + urlencode(parameters)
        return _query_result(
            await self.client.get(call, path), SubscriptionsPage(), "listed", _subscriptions_page
        )


class CreateTopicOperation(_Mutation):
    """Create a topic at a stable name."""

    _definition = definitions.CREATE_TOPIC_DEFINITION

    async def invoke(self, call: Call, input: CreateTopicInput) -> MutationAttempt[Topic]:
        """Confirm an existing topic only when the requested labels match."""
        if not _topic_pattern.fullmatch(input.name) or not _valid_labels(input.labels):
            return _mutation_branch("defect", Topic(), FailureKind.VALIDATION)
        return await _create_resource(
            self.client,
            call,
            input.name,
            _labels_field(input.labels),
            Topic(),
            lambda body: _topic(body, input.name),
            lambda value: _same_labels(input.labels, value.labels),
        )


class CreateSubscriptionOperation(_Mutation):
    """Create a pull subscription at a stable name."""

    _definition = definitions.CREATE_SUBSCRIPTION_DEFINITION

    async def invoke(self, call: Call, input: CreateSubscriptionInput) -> MutationAttempt[Subscription]:
        """Confirm an existing subscription when its requested settings match."""
        if (
            not _subscription_pattern.fullmatch(input.name)
            or not _topic_pattern.fullmatch(input.topic)
            or not _valid_deadline(input.ack_deadline_seconds)
            or not _valid_labels(input.labels)
        ):
            return _mutation_branch("defect", Subscription(), FailureKind.VALIDATION)
        payload = {"topic": input.topic, **_labels_field(input.labels)}
        if input.ack_deadline_seconds:
            payload["ackDeadlineSeconds"] = input.ack_deadline_seconds

        def decode(body: dict[str, Any]) -> Subscription:
            value = _subscription(body, input.name)
            if value.topic != input.topic:
                raise ValueError("unexpected subscription topic")
            return value

        def matches(value: Subscription) -> bool:
            return _same_labels(input.labels, value.labels) and (
                input.ack_deadline_seconds == 0 or value.ack_deadline_seconds == input.ack_deadline_seconds
            )

        return await _create_resource(self.client, call, input.name, payload, Subscription(), decode, matches)


class UpdateTopicLabelsOperation(_Mutation):
    """Replace the complete set of topic labels."""

    _definition = definitions.UPDATE_TOPIC_LABELS_DEFINITION

    async def invoke(self, call: Call, input: UpdateTopicLabelsInput) -> MutationAttempt[Topic]:
        """Clear the labels when the caller supplies an empty map."""
        if (
            not _topic_pattern.fullmatch(input.name)
            or input.labels is None
            or not _valid_labels(input.labels)
        ):
            return _mutation_branch("defect", Topic(), FailureKind.VALIDATION)
        payload = {"topic": {"name": input.name, **_labels_field(input.labels)}, "updateMask": "labels"}
        exchange = await self.client.request(call, "PATCH", "/v1/" + input.name, payload)
        return _update_result(
            exchange, call, input.name, input.labels, Topic(), lambda body: _topic(body, input.name)
        )


class UpdateSubscriptionLabelsOperation(_Mutation):
    """Replace the complete set of subscription labels."""

    _definition = definitions.UPDATE_SUBSCRIPTION_LABELS_DEFINITION

    async def invoke(self, call: Call, input: UpdateSubscriptionLabelsInput) -> MutationAttempt[Subscription]:
        """Clear the labels when the caller supplies an empty map."""
        if (
            not _subscription_pattern.fullmatch(input.name)
            or input.labels is None
            or not _valid_labels(input.labels)
        ):
            return _mutation_branch("defect", Subscription(), FailureKind.VALIDATION)
        payload = {
            "subscription": {"name": input.name, "topic": "", **_labels_field(input.labels)},
            "updateMask": "labels",
        }
        exchange = await self.client.request(call, "PATCH", "/v1/" + input.name, payload)
        return _update_result(
            exchange,
            call,
            input.name,
            input.labels,
            Subscription(),
            lambda body: _subscription(body, input.name),
        )


class DeleteTopicOperation(_Mutation):
    """Delete a topic by resource name."""

    _definition = definitions.DELETE_TOPIC_DEFINITION

    async def invoke(self, call: Call, input: DeleteTopicInput) -> MutationAttempt[DeletedTopic]:
        """Confirm the requested resource is absent."""
        if not _topic_pattern.fullmatch(input.name):
            return _mutation_branch("defect", DeletedTopic(), FailureKind.VALIDATION)
        exchange = await self.client.request(call, "DELETE", "/v1/" + input.name)
        return _delete_result(exchange, call, input.name, DeletedTopic(), DeletedTopic(input.name))


class DeleteSubscriptionOperation(_Mutation):
    """Delete a pull subscription by resource name."""

    _definition = definitions.DELETE_SUBSCRIPTION_DEFINITION

    async def invoke(
        self, call: Call, input: DeleteSubscriptionInput
    ) -> MutationAttempt[DeletedSubscription]:
        """Confirm the requested resource is absent."""
        if not _subscription_pattern.fullmatch(input.name):
            return _mutation_branch("defect", DeletedSubscription(), FailureKind.VALIDATION)
        exchange = await self.client.request(call, "DELETE", "/v1/" + input.name)
        return _delete_result(
            exchange, call, input.name, DeletedSubscription(), DeletedSubscription(input.name)
        )


class PullMessagesOperation(_Query):
    """Pull a bounded batch of messages from a subscription."""

    _definition = definitions.PULL_MESSAGES_DEFINITION

    async def invoke(self, call: Call, input: PullMessagesInput) -> QueryAttempt[PulledMessages]:
        """Return available deliveries and their temporary acknowledgement IDs."""
        if not _subscription_pattern.fullmatch(input.subscription) or not 1 <= input.max_messages <= 1000:
            return _query_branch("defect", PulledMessages(), FailureKind.VALIDATION)
        exchange = await self.client.request(
            call, "POST", "/v1/" + input.subscription + ":pull", {"maxMessages": input.max_messages}
        )
        return _query_result(exchange, PulledMessages(), "pulled", _pulled_messages, allow_not_found=True)


class AcknowledgeMessagesOperation(_Mutation):
    """Acknowledge previously pulled deliveries."""

    _definition = definitions.ACKNOWLEDGE_MESSAGES_DEFINITION

    async def invoke(
        self, call: Call, input: AcknowledgeMessagesInput
    ) -> MutationAttempt[AcknowledgedMessages]:
        """Confirm acknowledgement of the supplied IDs."""
        empty = AcknowledgedMessages()
        if (
            not _subscription_pattern.fullmatch(input.subscription)
            or not 1 <= len(input.ack_ids) <= 1000
            or any(not _valid_string(ack_id, 4096, required=True) for ack_id in input.ack_ids)
        ):
            return _mutation_branch("defect", empty, FailureKind.VALIDATION)
        exchange = await self.client.request(
            call,
            "POST",
            "/v1/" + input.subscription + ":acknowledge",
            {"ackIds": input.ack_ids},
        )
        failure = _mutation_failure(exchange, empty, allow_not_found=True)
        if failure is not None:
            return failure
        if exchange.status not in (200, 204):
            return _mutation_retry(FailureKind.AVAILABILITY, exchange.retry_after)
        return MutationAttempt.branch_result(
            "acknowledged",
            AcknowledgedMessages(len(input.ack_ids)),
            _receipt(call, input.subscription),
        )


class PublishMessageOperation(_Mutation):
    """Publish one message using a durable send limit."""

    _definition = definitions.PUBLISH_MESSAGE_DEFINITION

    async def invoke(self, call: Call, input: PublishMessageInput) -> MutationAttempt[PublishedMessage]:
        """Return the accepted message ID or report uncertainty at the send cap."""
        empty = PublishedMessage()
        if (
            not _topic_pattern.fullmatch(input.topic)
            or not (input.text or input.attributes)
            or len(input.text.encode()) > 1048576
            or not _valid_map(input.attributes, 100, 256, 1024)
        ):
            return _mutation_branch("defect", empty, FailureKind.VALIDATION)
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_branch("defect", empty, FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _mutation_retry(FailureKind.AVAILABILITY)
        if decision.marker is not None and decision.marker.provider_id:
            return _published(call, decision.marker.provider_id)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(empty, _failure(FailureKind.AVAILABILITY), Receipt())
        message: dict[str, Any] = {}
        if input.text:
            message["data"] = base64.b64encode(input.text.encode()).decode("ascii")
        if input.attributes:
            message["attributes"] = input.attributes

        async def send(_: datetime) -> Exchange:
            return await self.client.request(
                call, "POST", "/v1/" + input.topic + ":publish", {"messages": [message]}
            )

        try:
            exchange = await fence.dispatch(send)
            return await _publish_result(fence, call, exchange, decision.prior_send_upper_bound)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return _mutation_retry(FailureKind.AVAILABILITY)


async def _publish_result(
    fence: Fence,
    call: Call,
    exchange: Exchange,
    prior_sends: int,
) -> MutationAttempt[PublishedMessage]:
    empty = PublishedMessage()
    if exchange.status in (429, 503):
        await fence.record_can_resend()
        kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
        return _mutation_retry(kind, exchange.retry_after)
    cap_reached = prior_sends + 1 >= call.max_sends
    if exchange.error:
        kind = _transport_kind(exchange)
        if exchange.provably_not_sent:
            await fence.record_can_resend()
            if kind == FailureKind.AUTHENTICATION and not prior_sends:
                return _mutation_branch("defect", empty, kind)
            return _mutation_retry(kind)
        return (
            MutationAttempt.uncertain(empty, _failure(kind), Receipt())
            if cap_reached
            else _mutation_retry(kind)
        )
    if exchange.status != 200:
        if not prior_sends and _definite_refusal(exchange):
            await fence.record_can_resend()
            return _mutation_branch("providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        if cap_reached:
            return MutationAttempt.uncertain(empty, _failure(FailureKind.AVAILABILITY), Receipt())
        return _mutation_retry(FailureKind.AVAILABILITY, exchange.retry_after)
    document = _document(exchange.body)
    ids = document.get("messageIds") if document else None
    if not isinstance(ids, list) or len(ids) != 1 or not isinstance(ids[0], str) or not ids[0]:
        if cap_reached:
            return MutationAttempt.uncertain(empty, _failure(FailureKind.PROTOCOL), Receipt())
        return _mutation_retry(FailureKind.PROTOCOL)
    try:
        await fence.record_provider_id(ids[0])
    except CheckpointError:
        pass  # The returned message ID already confirms acceptance.
    return _published(call, ids[0])


def _published(call: Call, message_id: str) -> MutationAttempt[PublishedMessage]:
    return MutationAttempt.branch_result(
        "published", PublishedMessage(message_id), _receipt(call, message_id)
    )


async def _create_resource(
    client: Client,
    call: Call,
    name: str,
    payload: dict[str, Any],
    empty: _Output,
    decode: Callable[[dict[str, Any]], _Output],
    matches: Callable[[_Output], bool],
) -> MutationAttempt[_Output]:
    path = "/v1/" + name
    exchange = await client.request(call, "PUT", path, payload)
    if exchange.status == 409 and not exchange.error:
        read = await client.get(call, path)
        if read.error or read.status >= 500:
            return _mutation_retry(FailureKind.AVAILABILITY)
        value = _decode(read, decode) if read.status == 200 else None
        if value is not None and matches(value):
            return MutationAttempt.branch_result("created", value, _receipt(call, name))
        return _mutation_retry(FailureKind.CONFLICT, exchange.retry_after)
    failure = _mutation_failure(exchange, empty)
    if failure is not None:
        return failure
    value = _decode(exchange, decode) if exchange.status == 200 else None
    if value is None:
        return _mutation_retry(
            FailureKind.PROTOCOL if exchange.status == 200 else FailureKind.AVAILABILITY,
            exchange.retry_after if exchange.status != 200 else 0,
        )
    return MutationAttempt.branch_result("created", value, _receipt(call, name))


def _update_result(
    exchange: Exchange,
    call: Call,
    name: str,
    labels: dict[str, str],
    empty: _Output,
    decode: Callable[[dict[str, Any]], _Output],
) -> MutationAttempt[_Output]:
    failure = _mutation_failure(exchange, empty, allow_not_found=True)
    if failure is not None:
        return failure
    if exchange.status != 200:
        return _mutation_retry(FailureKind.AVAILABILITY, exchange.retry_after)
    value = _decode(exchange, decode)
    if not isinstance(value, (Topic, Subscription)) or not _same_labels(labels, value.labels):
        return _mutation_retry(FailureKind.PROTOCOL)
    return MutationAttempt.branch_result("updated", value, _receipt(call, name))


def _delete_result(
    exchange: Exchange,
    call: Call,
    name: str,
    empty: _Output,
    result: _Output,
) -> MutationAttempt[_Output]:
    if not exchange.error and (
        exchange.status in (200, 204) or (exchange.status == 404 and _definite_refusal(exchange))
    ):
        return MutationAttempt.branch_result("deleted", result, _receipt(call, name))
    failure = _mutation_failure(exchange, empty)
    return failure if failure is not None else _mutation_retry(FailureKind.AVAILABILITY, exchange.retry_after)


def _query_result(
    exchange: Exchange,
    empty: _Output,
    branch: str,
    decode: Callable[[dict[str, Any]], _Output],
    *,
    allow_not_found: bool = False,
) -> QueryAttempt[_Output]:
    if exchange.error:
        kind = _transport_kind(exchange)
        if kind == FailureKind.AUTHENTICATION:
            return _query_branch("defect", empty, kind)
        if kind == FailureKind.RESPONSE_TOO_LARGE:
            return _query_branch("invalidResponse", empty, kind)
        return QueryAttempt.retry(_failure(kind))
    if allow_not_found and exchange.status == 404:
        return _query_branch("notFound", empty, FailureKind.NOT_FOUND)
    if exchange.status in (408, 429) or exchange.status >= 500:
        return QueryAttempt.retry(_failure(FailureKind.AVAILABILITY), exchange.retry_after)
    if exchange.status != 200:
        return _query_branch("providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    value = _decode(exchange, decode)
    if value is None:
        return _query_branch("invalidResponse", empty, FailureKind.PROTOCOL)
    return QueryAttempt.branch_result(branch, value, Receipt())


def _mutation_failure(
    exchange: Exchange,
    empty: _Output,
    *,
    allow_not_found: bool = False,
) -> MutationAttempt[_Output] | None:
    if exchange.error:
        kind = _transport_kind(exchange)
        return (
            _mutation_branch("defect", empty, kind)
            if kind == FailureKind.AUTHENTICATION
            else _mutation_retry(kind)
        )
    if not _definite_refusal(exchange):
        return None
    if allow_not_found and exchange.status == 404:
        return _mutation_branch("notFound", empty, FailureKind.NOT_FOUND)
    return _mutation_branch("providerRejected", empty, FailureKind.PROVIDER_REJECTION)


def _definite_refusal(exchange: Exchange) -> bool:
    if exchange.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    document = _document(exchange.body)
    error = document.get("error") if document is not None and len(document) == 1 else None
    return (
        isinstance(error, dict)
        and type(error.get("code")) is int
        and error["code"] == exchange.status
        and isinstance(error.get("status"), str)
        and bool(error["status"])
    )


def _failure(kind: FailureKind) -> Failure:
    return Failure(kind, "google-pubsub", "topicManagement", "Pub/Sub request failed: " + kind.value)


def _transport_kind(exchange: Exchange) -> FailureKind:
    if exchange.error == "credential":
        return FailureKind.AUTHENTICATION
    if exchange.error == "too_large":
        return FailureKind.RESPONSE_TOO_LARGE
    return FailureKind.TRANSPORT


def _query_branch(branch: str, empty: _Output, kind: FailureKind) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(kind))


def _mutation_branch(branch: str, empty: _Output, kind: FailureKind) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(kind))


def _mutation_retry(kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(kind), delay)


def _receipt(call: Call, name: str) -> Receipt:
    return Receipt(
        call_id=call.id, provider="google-pubsub", provider_object_id=name, observed_at=datetime.now(UTC)
    )


def _decode(exchange: Exchange, decode: Callable[[dict[str, Any]], _Output]) -> _Output | None:
    document = _document(exchange.body)
    if document is None:
        return None
    try:
        return decode(document)
    except (ValueError, TypeError):
        return None


def _topic(document: dict[str, Any], name: str) -> Topic:
    if document.get("name") != name:
        raise ValueError("unexpected topic name")
    labels = _string_map(document.get("labels"))
    if not _valid_labels(labels):
        raise ValueError("invalid topic labels")
    return Topic(name, labels)


def _subscription(document: dict[str, Any], name: str | None = None) -> Subscription:
    actual_name, topic = _string(document.get("name")), _string(document.get("topic"))
    deadline = document.get("ackDeadlineSeconds")
    if deadline is None:
        deadline = 0
    labels = _string_map(document.get("labels"))
    if (
        (name is not None and actual_name != name)
        or not _subscription_pattern.fullmatch(actual_name)
        or (topic != "_deleted-topic_" and not _topic_pattern.fullmatch(topic))
        or type(deadline) is not int
        or not _valid_deadline(deadline)
        or not _valid_labels(labels)
    ):
        raise ValueError("invalid subscription")
    return Subscription(actual_name, topic, deadline, labels)


def _subscriptions_page(document: dict[str, Any]) -> SubscriptionsPage:
    return SubscriptionsPage(
        tuple(_subscription(value) for value in _objects(document.get("subscriptions"))),
        _string(document.get("nextPageToken")),
    )


def _pulled_messages(document: dict[str, Any]) -> PulledMessages:
    received: list[ReceivedMessage] = []
    for value in _objects(document.get("receivedMessages")):
        ack_id, message = _string(value.get("ackId")), value.get("message")
        if not ack_id or not isinstance(message, dict):
            raise ValueError("invalid delivery")
        message_id, data = _string(message.get("messageId")), _string(message.get("data"))
        attributes = _string_map(message.get("attributes"))
        if not message_id or not (data or attributes):
            raise ValueError("invalid message")
        if data:
            base64.b64decode(data.replace("\r", "").replace("\n", ""), validate=True)
        received.append(ReceivedMessage(ack_id, PulledMessage(message_id, data, attributes)))
    return PulledMessages(tuple(received))


def _string(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected a string")
    return value


def _objects(value: Any) -> list[dict[str, Any]]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(entry, dict) for entry in value):
        raise ValueError("expected a list of objects")
    return value


def _string_map(value: Any) -> dict[str, str]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("expected string map")
    return {key: _string(item) for key, item in value.items()}


def _valid_string(value: str, maximum: int, *, required: bool = False) -> bool:
    return (
        (not required or bool(value))
        and len(value.encode()) <= maximum
        and "\r" not in value
        and "\n" not in value
    )


def _valid_map(values: dict[str, str], maximum: int, max_key: int, max_value: int) -> bool:
    return len(values) <= maximum and all(
        _valid_string(key, max_key, required=True) and _valid_string(value, max_value)
        for key, value in values.items()
    )


def _valid_labels(labels: dict[str, str]) -> bool:
    return _valid_map(labels, 64, 63, 63)


def _labels_field(labels: dict[str, str]) -> dict[str, Any]:
    return {"labels": labels} if labels else {}


def _same_labels(requested: dict[str, str], received: dict[str, str]) -> bool:
    return len(requested) == len(received) and all(
        requested.get(key, "") == value for key, value in received.items()
    )


def _valid_deadline(seconds: int) -> bool:
    return seconds == 0 or 10 <= seconds <= 600
