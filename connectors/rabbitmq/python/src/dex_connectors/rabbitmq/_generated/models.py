# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field

# PublishMessageInput identifies an exchange and supplies one UTF-8 message.
@dataclass(frozen=True, slots=True)
class PublishMessageInput:
    # VirtualHost is the exact virtual host, commonly /.
    virtual_host: str = _dataclass_field(default='', metadata={'dex_json_name': 'virtualHost'})
    # Exchange is the exchange name; an empty name selects the default exchange.
    exchange: str = ''
    # RoutingKey selects the destination binding or queue for the default exchange.
    routing_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'routingKey'})
    # Payload is the UTF-8 message body.
    payload: str = ''


setattr(PublishMessageInput, '__module__', 'dex_connectors.rabbitmq.models')


# PublishedMessage reports whether the message reached at least one queue.
@dataclass(frozen=True, slots=True)
class PublishedMessage:
    # Routed is true when RabbitMQ routed the message to a queue.
    routed: bool = False


setattr(PublishedMessage, '__module__', 'dex_connectors.rabbitmq.models')


# GetQueueMetricsInput identifies one queue within one virtual host.
@dataclass(frozen=True, slots=True)
class GetQueueMetricsInput:
    # VirtualHost is the exact RabbitMQ virtual host, commonly /.
    virtual_host: str = _dataclass_field(default='', metadata={'dex_json_name': 'virtualHost'})
    # Name is the exact queue name displayed in the Management UI.
    name: str = ''


setattr(GetQueueMetricsInput, '__module__', 'dex_connectors.rabbitmq.models')


# QueueMetrics contains bounded queue identity and current counts.
@dataclass(frozen=True, slots=True)
class QueueMetrics:
    # VirtualHost is the virtual host returned by RabbitMQ.
    virtual_host: str = _dataclass_field(default='', metadata={'dex_json_name': 'virtualHost'})
    # Name is the queue name returned by RabbitMQ.
    name: str = ''
    # Messages is the total current message count.
    messages: int = 0
    # Consumers is the current consumer count.
    consumers: int = 0
    # State is the provider's current queue state.
    state: str = ''


setattr(QueueMetrics, '__module__', 'dex_connectors.rabbitmq.models')
