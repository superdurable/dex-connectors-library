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
