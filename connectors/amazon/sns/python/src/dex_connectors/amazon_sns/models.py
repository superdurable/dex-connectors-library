# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public Amazon SNS models generated from the Go contract."""

from dataclasses import dataclass, field

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.models import CreateTopicInput as CreateTopicInput
from ._generated.models import ListSubscriptionsByTopicInput as ListSubscriptionsByTopicInput
from ._generated.models import ListSubscriptionsInput as ListSubscriptionsInput
from ._generated.models import ListTopicsInput as ListTopicsInput
from ._generated.models import (
    NotificationReceivedTriggerConfiguration as NotificationReceivedTriggerConfiguration,
)
from ._generated.models import PublishedMessage as PublishedMessage
from ._generated.models import PublishMessageInput as PublishMessageInput
from ._generated.models import SetSubscriptionAttributeInput as SetSubscriptionAttributeInput
from ._generated.models import SetTopicAttributeInput as SetTopicAttributeInput
from ._generated.models import SubscribeEndpointInput as SubscribeEndpointInput
from ._generated.models import SubscriptionARNInput as SubscriptionARNInput
from ._generated.models import SubscriptionAttributes as SubscriptionAttributes
from ._generated.models import SubscriptionIdentity as SubscriptionIdentity
from ._generated.models import SubscriptionPage as SubscriptionPage
from ._generated.models import SubscriptionSummary as SubscriptionSummary
from ._generated.models import TopicARNInput as TopicARNInput
from ._generated.models import TopicAttributes as TopicAttributes
from ._generated.models import TopicIdentity as TopicIdentity
from ._generated.models import TopicPage as TopicPage


@dataclass(frozen=True, slots=True)
class SNSNotification:
    """SNS notification projected from its signed fields, with the full timestamp precision."""

    message_id: str = field(metadata={"dex_json_name": "messageID"})
    """Stable SNS message ID shared by all redeliveries."""
    topic_arn: str = field(metadata={"dex_json_name": "topicARN"})
    """ARN of the active subscription's topic."""
    message: str
    """Signed UTF-8 publisher message."""
    published_at: str = field(metadata={"dex_json_name": "publishedAt"})
    """Signed publication time in UTC RFC 3339 format, preserving up to nine fractional digits."""
    subject: str = field(default="", metadata={"dex_json_omit_default": True})
    """Optional signed subject, omitted from JSON when empty."""
