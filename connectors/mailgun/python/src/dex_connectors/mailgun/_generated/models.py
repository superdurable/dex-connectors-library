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


# GetEventsInput selects one sending domain and a bounded events page.
@dataclass(frozen=True, slots=True)
class GetEventsInput:
    # Domain is a Mailgun sending domain such as example.test.
    domain: str = ''
    # Limit is at most 300 events; zero uses Mailgun's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(GetEventsInput, '__module__', 'dex_connectors.mailgun.models')


# Event identifies one Mailgun delivery event.
@dataclass(frozen=True, slots=True)
class Event:
    # ID is the event's provider identifier.
    id: str = ''
    # Event is the event kind, such as delivered.
    event: str = ''
    # Timestamp is epoch seconds, including any fractional seconds.
    timestamp: float = 0.0


setattr(Event, '__module__', 'dex_connectors.mailgun.models')


# EventsOutput contains one domain events page.
@dataclass(frozen=True, slots=True)
class EventsOutput:
    # Events is the returned event page.
    events: tuple[Event, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'events', _replace_nil_slices(self.events, 1))


EventsOutput.__annotations__['events'] = tuple[Event, ...] | None
EventsOutput.__dataclass_fields__['events'].type = tuple[Event, ...] | None
setattr(EventsOutput, '__module__', 'dex_connectors.mailgun.models')


# ListDomainsInput selects one account domains page.
@dataclass(frozen=True, slots=True)
class ListDomainsInput:
    # Limit is at most 1000 domains; zero uses Mailgun's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Skip is the zero-based offset into the account domain list.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListDomainsInput, '__module__', 'dex_connectors.mailgun.models')


# Domain identifies one Mailgun sending domain.
@dataclass(frozen=True, slots=True)
class Domain:
    # Name is the DNS domain name.
    name: str = ''
    # State is the provider's verification state.
    state: str = ''


setattr(Domain, '__module__', 'dex_connectors.mailgun.models')


# DomainsOutput holds one domains page and the account count.
@dataclass(frozen=True, slots=True)
class DomainsOutput:
    # Domains is the page of sending domains.
    domains: tuple[Domain, ...] = ()
    # TotalCount is the provider-reported account domain count.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'domains', _replace_nil_slices(self.domains, 1))


DomainsOutput.__annotations__['domains'] = tuple[Domain, ...] | None
DomainsOutput.__dataclass_fields__['domains'].type = tuple[Domain, ...] | None
setattr(DomainsOutput, '__module__', 'dex_connectors.mailgun.models')


# MessageHeader is one validated name and value for an email header.
@dataclass(frozen=True, slots=True)
class MessageHeader:
    # Name is the header name without Mailgun's h: prefix.
    name: str = ''
    # Value is the header value without line breaks.
    value: str = ''


setattr(MessageHeader, '__module__', 'dex_connectors.mailgun.models')


# SendMessageInput selects a verified domain and email content for one send.
@dataclass(frozen=True, slots=True)
class SendMessageInput:
    # DomainName is the verified sending domain from Mailgun > Send > Domains.
    domain_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'domainName'})
    # From is an authorized sender email address on that domain.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To is a non-empty list of recipient email addresses.
    to: tuple[str, ...] = ()
    # Cc lists optional visible copy recipients.
    cc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Bcc lists optional blind copy recipients.
    bcc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # ReplyTo is an optional reply address.
    reply_to: str = _dataclass_field(default='', metadata={'dex_json_name': 'replyTo', 'dex_json_omit_default': True})
    # Subject is the bounded email subject.
    subject: str = ''
    # Text is the optional plain-text body; either Text or HTML is required.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # HTML is the optional HTML body; either Text or HTML is required.
    html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Tags are optional Mailgun analytics tags.
    tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # CustomHeaders are optional email headers sent with Mailgun's h: prefix.
    custom_headers: tuple[MessageHeader, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'customHeaders', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


SendMessageInput.__annotations__['to'] = tuple[str, ...] | None
SendMessageInput.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(SendMessageInput, '__module__', 'dex_connectors.mailgun.models')


# SentMessage contains Mailgun's confirmed message ID.
@dataclass(frozen=True, slots=True)
class SentMessage:
    # ID identifies the queued Mailgun message.
    id: str = ''


setattr(SentMessage, '__module__', 'dex_connectors.mailgun.models')
