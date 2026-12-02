# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# PublishMessageInput sends one UTF-8 text message.
@dataclass(frozen=True, slots=True)
class PublishMessageInput:
    # Topic is the full topic resource name.
    topic: str = ''
    # Text is the non-empty UTF-8 payload, encoded as base64 on the wire.
    text: str = ''
    # Attributes are optional message metadata.
    attributes: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(PublishMessageInput, '__module__', 'dex_connectors.google_pubsub.models')


# PublishedMessage identifies a message accepted by Pub/Sub.
@dataclass(frozen=True, slots=True)
class PublishedMessage:
    # MessageID is the provider-assigned message identity.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(PublishedMessage, '__module__', 'dex_connectors.google_pubsub.models')


# PullMessagesInput selects a bounded batch from a pull subscription.
@dataclass(frozen=True, slots=True)
class PullMessagesInput:
    # Subscription is the full subscription resource name.
    subscription: str = ''
    # MaxMessages is the maximum messages to return, from 1 through 1000.
    max_messages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxMessages'})


setattr(PullMessagesInput, '__module__', 'dex_connectors.google_pubsub.models')


# PulledMessage is the provider's base64-encoded message payload and metadata.
@dataclass(frozen=True, slots=True)
class PulledMessage:
    # MessageID is the provider's message identity.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # Data is the base64-encoded message payload.
    data: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Attributes are provider message metadata.
    attributes: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(PulledMessage, '__module__', 'dex_connectors.google_pubsub.models')


# ReceivedMessage pairs a message with its temporary acknowledgement ID.
@dataclass(frozen=True, slots=True)
class ReceivedMessage:
    # AckID is passed to AcknowledgeMessages before its deadline.
    ack_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'ackId'})
    # Message is the delivered payload.
    message: PulledMessage = _dataclass_field(default_factory=PulledMessage)


setattr(ReceivedMessage, '__module__', 'dex_connectors.google_pubsub.models')


# PulledMessages is one bounded pull response.
@dataclass(frozen=True, slots=True)
class PulledMessages:
    # ReceivedMessages contains the currently available deliveries.
    received_messages: tuple[ReceivedMessage, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'receivedMessages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'received_messages', _replace_nil_slices(self.received_messages, 1))


PulledMessages.__annotations__['received_messages'] = tuple[ReceivedMessage, ...] | None
PulledMessages.__dataclass_fields__['received_messages'].type = tuple[ReceivedMessage, ...] | None
setattr(PulledMessages, '__module__', 'dex_connectors.google_pubsub.models')


# AcknowledgeMessagesInput confirms a bounded set of deliveries.
@dataclass(frozen=True, slots=True)
class AcknowledgeMessagesInput:
    # Subscription is the full subscription resource name.
    subscription: str = ''
    # AckIDs are temporary IDs returned by PullMessages.
    ack_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'ackIds'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ack_ids', _replace_nil_slices(self.ack_ids, 1))


AcknowledgeMessagesInput.__annotations__['ack_ids'] = tuple[str, ...] | None
AcknowledgeMessagesInput.__dataclass_fields__['ack_ids'].type = tuple[str, ...] | None
setattr(AcknowledgeMessagesInput, '__module__', 'dex_connectors.google_pubsub.models')


# AcknowledgedMessages reports how many IDs were submitted.
@dataclass(frozen=True, slots=True)
class AcknowledgedMessages:
    # AcknowledgedCount is the number of IDs submitted to Pub/Sub.
    acknowledged_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'acknowledgedCount'})


setattr(AcknowledgedMessages, '__module__', 'dex_connectors.google_pubsub.models')


# ListSubscriptionsInput selects one project page.
@dataclass(frozen=True, slots=True)
class ListSubscriptionsInput:
    # ProjectID is the Google Cloud project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # PageSize is 1 through 100; zero uses the provider default.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is a token from a previous page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListSubscriptionsInput, '__module__', 'dex_connectors.google_pubsub.models')


# Subscription is the supported pull subscription configuration.
@dataclass(frozen=True, slots=True)
class Subscription:
    # Name is the full subscription resource name.
    name: str = ''
    # Topic is the full source topic resource name.
    topic: str = ''
    # AckDeadlineSeconds is the provider's acknowledgement deadline in seconds.
    ack_deadline_seconds: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ackDeadlineSeconds', 'dex_json_omit_default': True})
    # Labels are provider metadata labels.
    labels: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(Subscription, '__module__', 'dex_connectors.google_pubsub.models')


# SubscriptionsPage contains one bounded list page.
@dataclass(frozen=True, slots=True)
class SubscriptionsPage:
    # Subscriptions are the returned subscriptions.
    subscriptions: tuple[Subscription, ...] = ()
    # NextPageToken is passed to a later list request.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscriptions', _replace_nil_slices(self.subscriptions, 1))


SubscriptionsPage.__annotations__['subscriptions'] = tuple[Subscription, ...] | None
SubscriptionsPage.__dataclass_fields__['subscriptions'].type = tuple[Subscription, ...] | None
setattr(SubscriptionsPage, '__module__', 'dex_connectors.google_pubsub.models')


# GetSubscriptionInput identifies a subscription.
@dataclass(frozen=True, slots=True)
class GetSubscriptionInput:
    # Name is the full subscription resource name.
    name: str = ''


setattr(GetSubscriptionInput, '__module__', 'dex_connectors.google_pubsub.models')


# CreateSubscriptionInput creates a pull subscription at a stable name.
@dataclass(frozen=True, slots=True)
class CreateSubscriptionInput:
    # Name is the full subscription resource name.
    name: str = ''
    # Topic is the full topic resource name.
    topic: str = ''
    # AckDeadlineSeconds is 10 through 600, or zero for the provider default.
    ack_deadline_seconds: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ackDeadlineSeconds', 'dex_json_omit_default': True})
    # Labels are optional provider labels.
    labels: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(CreateSubscriptionInput, '__module__', 'dex_connectors.google_pubsub.models')


# UpdateSubscriptionLabelsInput replaces all labels of one subscription.
@dataclass(frozen=True, slots=True)
class UpdateSubscriptionLabelsInput:
    # Name is the full subscription resource name.
    name: str = ''
    # Labels is the complete replacement map; empty clears the labels.
    labels: dict[str, str] | None = None


setattr(UpdateSubscriptionLabelsInput, '__module__', 'dex_connectors.google_pubsub.models')


# DeleteSubscriptionInput identifies one subscription to delete.
@dataclass(frozen=True, slots=True)
class DeleteSubscriptionInput:
    # Name is the full subscription resource name.
    name: str = ''


setattr(DeleteSubscriptionInput, '__module__', 'dex_connectors.google_pubsub.models')


# DeletedSubscription confirms the requested resource name.
@dataclass(frozen=True, slots=True)
class DeletedSubscription:
    # Name is the requested subscription resource name.
    name: str = ''


setattr(DeletedSubscription, '__module__', 'dex_connectors.google_pubsub.models')


# GetTopicInput identifies one Pub/Sub topic.
@dataclass(frozen=True, slots=True)
class GetTopicInput:
    # Name is a full projects/{project}/topics/{topic} resource name.
    name: str = ''


setattr(GetTopicInput, '__module__', 'dex_connectors.google_pubsub.models')


# Topic identifies a Pub/Sub topic by its full resource name.
@dataclass(frozen=True, slots=True)
class Topic:
    # Name has the form projects/{project-id}/topics/{topic-id}.
    name: str = ''
    # Labels are the topic's provider labels when returned.
    labels: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(Topic, '__module__', 'dex_connectors.google_pubsub.models')


# CreateTopicInput creates a topic at a stable name.
@dataclass(frozen=True, slots=True)
class CreateTopicInput:
    # Name is the full resource name chosen by the caller.
    name: str = ''
    # Labels are optional provider labels assigned at creation.
    labels: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(CreateTopicInput, '__module__', 'dex_connectors.google_pubsub.models')


# UpdateTopicLabelsInput replaces all labels of an existing topic.
@dataclass(frozen=True, slots=True)
class UpdateTopicLabelsInput:
    # Name is the full resource name of the topic.
    name: str = ''
    # Labels is the complete replacement map; an empty map clears all labels.
    labels: dict[str, str] | None = None


setattr(UpdateTopicLabelsInput, '__module__', 'dex_connectors.google_pubsub.models')


# DeleteTopicInput identifies a topic to delete.
@dataclass(frozen=True, slots=True)
class DeleteTopicInput:
    # Name is the full resource name of the topic.
    name: str = ''


setattr(DeleteTopicInput, '__module__', 'dex_connectors.google_pubsub.models')


# DeletedTopic confirms the topic name removed by the request.
@dataclass(frozen=True, slots=True)
class DeletedTopic:
    # Name is the requested topic name.
    name: str = ''


setattr(DeletedTopic, '__module__', 'dex_connectors.google_pubsub.models')


# ListTopicsInput selects one bounded page of topics in a Google Cloud project.
@dataclass(frozen=True, slots=True)
class ListTopicsInput:
    # ProjectID is the Google Cloud project ID shown in Pub/Sub Topics.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # PageSize limits this page to 1 through 100 topics; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is returned by the previous page; blank selects the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListTopicsInput, '__module__', 'dex_connectors.google_pubsub.models')


# TopicsPage holds one page of topic names and its next cursor.
@dataclass(frozen=True, slots=True)
class TopicsPage:
    # Topics are visible to the authorized Google identity.
    topics: tuple[Topic, ...] = ()
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'topics', _replace_nil_slices(self.topics, 1))


TopicsPage.__annotations__['topics'] = tuple[Topic, ...] | None
TopicsPage.__dataclass_fields__['topics'].type = tuple[Topic, ...] | None
setattr(TopicsPage, '__module__', 'dex_connectors.google_pubsub.models')
