# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# CreateTopicInput names a standard topic; an existing owned name returns its ARN.
@dataclass(frozen=True, slots=True)
class CreateTopicInput:
    # Name is the console Topics > Create topic name, 1–256 letters, digits, underscores, or hyphens.
    name: str = ''


setattr(CreateTopicInput, '__module__', 'dex_connectors.amazon_sns.models')


# TopicIdentity identifies the topic after a write.
@dataclass(frozen=True, slots=True)
class TopicIdentity:
    # TopicARN is the complete regional SNS topic ARN.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})


setattr(TopicIdentity, '__module__', 'dex_connectors.amazon_sns.models')


# TopicARNInput names the topic to delete in the connection's Region.
@dataclass(frozen=True, slots=True)
class TopicARNInput:
    # TopicARN is the complete ARN shown in SNS Console > Topics > selected topic.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})


setattr(TopicARNInput, '__module__', 'dex_connectors.amazon_sns.models')


# SetTopicAttributeInput replaces one supported topic attribute.
@dataclass(frozen=True, slots=True)
class SetTopicAttributeInput:
    # TopicARN is the complete ARN shown in SNS Console > Topics > selected topic.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})
    # AttributeName is one of DisplayName, TracingConfig, or MaximumMessageSize.
    attribute_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'attributeName'})
    # AttributeValue is the full replacement value, not an incremental change.
    attribute_value: str = _dataclass_field(default='', metadata={'dex_json_name': 'attributeValue'})


setattr(SetTopicAttributeInput, '__module__', 'dex_connectors.amazon_sns.models')


# TopicAttributes contains non-secret settings returned for one SNS topic.
@dataclass(frozen=True, slots=True)
class TopicAttributes:
    # TopicARN is the requested SNS topic.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})
    # Attributes contains the provider's named settings.
    attributes: dict[str, str] | None = None


setattr(TopicAttributes, '__module__', 'dex_connectors.amazon_sns.models')


# PublishMessageInput sends a plain UTF-8 message to a regional SNS topic.
@dataclass(frozen=True, slots=True)
class PublishMessageInput:
    # TopicARN is the complete ARN from SNS Console > Topics > selected topic.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})
    # Message is the UTF-8 message body, at most 256 KiB with the topic's default size limit.
    message: str = ''
    # Subject is optional and appears in email notifications; at most 100 characters.
    subject: str = ''


setattr(PublishMessageInput, '__module__', 'dex_connectors.amazon_sns.models')


# PublishedMessage identifies a message accepted by SNS; delivery is asynchronous.
@dataclass(frozen=True, slots=True)
class PublishedMessage:
    # MessageID is the SNS-assigned identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageID'})


setattr(PublishedMessage, '__module__', 'dex_connectors.amazon_sns.models')


# ListTopicsInput requests the first page when NextToken is empty.
@dataclass(frozen=True, slots=True)
class ListTopicsInput:
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken'})


setattr(ListTopicsInput, '__module__', 'dex_connectors.amazon_sns.models')


# TopicPage contains up to 100 topic ARNs and a continuation token.
@dataclass(frozen=True, slots=True)
class TopicPage:
    topic_ar_ns: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'topicARNs'})
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'topic_ar_ns', _replace_nil_slices(self.topic_ar_ns, 1))


TopicPage.__annotations__['topic_ar_ns'] = tuple[str, ...] | None
TopicPage.__dataclass_fields__['topic_ar_ns'].type = tuple[str, ...] | None
setattr(TopicPage, '__module__', 'dex_connectors.amazon_sns.models')


# SubscribeEndpointInput names a topic and a delivery destination.
@dataclass(frozen=True, slots=True)
class SubscribeEndpointInput:
    # TopicARN is the complete ARN from SNS Console > Topics.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})
    # Protocol is https, email, sqs, or lambda.
    protocol: str = ''
    # Endpoint is a public HTTPS URL, email address, SQS ARN, or Lambda ARN matching Protocol.
    endpoint: str = ''


setattr(SubscribeEndpointInput, '__module__', 'dex_connectors.amazon_sns.models')


# SubscriptionIdentity identifies one SNS subscription.
@dataclass(frozen=True, slots=True)
class SubscriptionIdentity:
    # SubscriptionARN is the ARN returned by SNS, including while confirmation is pending.
    subscription_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionARN'})
    # TopicARN is the subscribed topic when known.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN', 'dex_json_omit_default': True})
    # Protocol is the delivery protocol when known.
    protocol: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Endpoint is the notification destination when known.
    endpoint: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SubscriptionIdentity, '__module__', 'dex_connectors.amazon_sns.models')


# ListSubscriptionsByTopicInput selects a topic and one list page.
@dataclass(frozen=True, slots=True)
class ListSubscriptionsByTopicInput:
    # TopicARN is the topic ARN from SNS Console > Topics.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})
    # NextToken resumes a previous page; blank starts at the beginning.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})


setattr(ListSubscriptionsByTopicInput, '__module__', 'dex_connectors.amazon_sns.models')


# SubscriptionSummary is one SNS list entry.
@dataclass(frozen=True, slots=True)
class SubscriptionSummary:
    # SubscriptionARN is the subscription ARN or PendingConfirmation.
    subscription_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionARN'})
    # TopicARN is the subscribed topic.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})
    # Protocol is the delivery protocol.
    protocol: str = ''
    # Endpoint is the notification destination.
    endpoint: str = ''
    # Owner is the AWS account ID that owns the subscription.
    owner: str = ''


setattr(SubscriptionSummary, '__module__', 'dex_connectors.amazon_sns.models')


# SubscriptionPage contains up to 100 entries and a continuation token.
@dataclass(frozen=True, slots=True)
class SubscriptionPage:
    # Subscriptions contains the returned entries.
    subscriptions: tuple[SubscriptionSummary, ...] = ()
    # NextToken continues the listing; blank means the final page.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscriptions', _replace_nil_slices(self.subscriptions, 1))


SubscriptionPage.__annotations__['subscriptions'] = tuple[SubscriptionSummary, ...] | None
SubscriptionPage.__dataclass_fields__['subscriptions'].type = tuple[SubscriptionSummary, ...] | None
setattr(SubscriptionPage, '__module__', 'dex_connectors.amazon_sns.models')


# ListSubscriptionsInput selects one account subscription page.
@dataclass(frozen=True, slots=True)
class ListSubscriptionsInput:
    # NextToken resumes a previous page; blank starts at the beginning.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})


setattr(ListSubscriptionsInput, '__module__', 'dex_connectors.amazon_sns.models')


# SubscriptionARNInput names one SNS subscription.
@dataclass(frozen=True, slots=True)
class SubscriptionARNInput:
    # SubscriptionARN is copied from SNS Console > Subscriptions.
    subscription_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionARN'})


setattr(SubscriptionARNInput, '__module__', 'dex_connectors.amazon_sns.models')


# SubscriptionAttributes contains non-secret SNS subscription settings.
@dataclass(frozen=True, slots=True)
class SubscriptionAttributes:
    # SubscriptionARN is the requested subscription.
    subscription_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionARN'})
    # Attributes contains the provider's named settings.
    attributes: dict[str, str] | None = None


setattr(SubscriptionAttributes, '__module__', 'dex_connectors.amazon_sns.models')


# SetSubscriptionAttributeInput replaces one delivery or filter setting.
@dataclass(frozen=True, slots=True)
class SetSubscriptionAttributeInput:
    # SubscriptionARN is copied from SNS Console > Subscriptions.
    subscription_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionARN'})
    # AttributeName is RawMessageDelivery, FilterPolicy, or FilterPolicyScope.
    attribute_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'attributeName'})
    # AttributeValue is the complete replacement; blank is invalid.
    attribute_value: str = _dataclass_field(default='', metadata={'dex_json_name': 'attributeValue'})


setattr(SetSubscriptionAttributeInput, '__module__', 'dex_connectors.amazon_sns.models')


# SNSNotification is one RSA signature-verified SNS message.
@dataclass(frozen=True, slots=True)
class SNSNotification:
    # MessageID is the provider-assigned stable notification ID.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageID'})
    # TopicARN is the publishing topic.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})
    # Subject is the optional email subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Message is the UTF-8 publisher payload.
    message: str = ''
    # PublishedAt is the SNS signed timestamp.
    published_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'publishedAt', 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.published_at, str):
            object.__setattr__(self, 'published_at', parse_go_datetime(self.published_at, 'published_at'))
        elif self.published_at is not None:
            validate_go_datetime(self.published_at, 'published_at')


setattr(SNSNotification, '__module__', 'dex_connectors.amazon_sns.models')


# NotificationReceivedTriggerConfiguration selects exactly one SNS topic.
@dataclass(frozen=True, slots=True)
class NotificationReceivedTriggerConfiguration:
    # TopicARN is copied from SNS Console > Topics and must match the connection Region.
    topic_arn: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicARN'})


setattr(NotificationReceivedTriggerConfiguration, '__module__', 'dex_connectors.amazon_sns.models')
