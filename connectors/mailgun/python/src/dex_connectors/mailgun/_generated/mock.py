# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Domain, DomainsOutput, Event, EventsOutput, GetEventsInput, ListDomainsInput, MessageHeader, SendMessageInput, SentMessage
from .definitions import CONNECTOR_ID, DEFECT, GET_EVENTS_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DOMAINS_DEFINITION, PROVIDER_REJECTED, SEND_MESSAGE_DEFINITION, SENT, UNCERTAIN

def get_events_listed(value: EventsOutput, failure: Failure | None = None) -> Case[EventsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(get_events_listed, '__module__', "dex_connectors.mailgun.mailgunmock")

def get_events_provider_rejected(value: EventsOutput, failure: Failure | None = None) -> Case[EventsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_events_provider_rejected, '__module__', "dex_connectors.mailgun.mailgunmock")

def get_events_invalid_response(value: EventsOutput, failure: Failure | None = None) -> Case[EventsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_events_invalid_response, '__module__', "dex_connectors.mailgun.mailgunmock")

def get_events_defect(value: EventsOutput, failure: Failure | None = None) -> Case[EventsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_events_defect, '__module__', "dex_connectors.mailgun.mailgunmock")

def get_events_retry(failure: Failure, after_seconds: float = 0) -> Case[EventsOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_events_retry, '__module__', "dex_connectors.mailgun.mailgunmock")

def get_events_listed_default() -> Case[EventsOutput]:
    return Case.branch_result(LISTED, EventsOutput(events=(Event(id='event_meridian', event='delivered', timestamp=1793100000),)))

setattr(get_events_listed_default, '__module__', "dex_connectors.mailgun.mailgunmock")

def list_domains_listed(value: DomainsOutput, failure: Failure | None = None) -> Case[DomainsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_domains_listed, '__module__', "dex_connectors.mailgun.mailgunmock")

def list_domains_provider_rejected(value: DomainsOutput, failure: Failure | None = None) -> Case[DomainsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_domains_provider_rejected, '__module__', "dex_connectors.mailgun.mailgunmock")

def list_domains_invalid_response(value: DomainsOutput, failure: Failure | None = None) -> Case[DomainsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_domains_invalid_response, '__module__', "dex_connectors.mailgun.mailgunmock")

def list_domains_defect(value: DomainsOutput, failure: Failure | None = None) -> Case[DomainsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_domains_defect, '__module__', "dex_connectors.mailgun.mailgunmock")

def list_domains_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_domains_retry, '__module__', "dex_connectors.mailgun.mailgunmock")

def list_domains_listed_default() -> Case[DomainsOutput]:
    return Case.branch_result(LISTED, DomainsOutput(domains=(Domain(name='example.test', state='active'),), total_count=1))

setattr(list_domains_listed_default, '__module__', "dex_connectors.mailgun.mailgunmock")

def send_message_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_message_sent, '__module__', "dex_connectors.mailgun.mailgunmock")

def send_message_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_message_provider_rejected, '__module__', "dex_connectors.mailgun.mailgunmock")

def send_message_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_message_uncertain, '__module__', "dex_connectors.mailgun.mailgunmock")

def send_message_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_message_defect, '__module__', "dex_connectors.mailgun.mailgunmock")

def send_message_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_message_retry, '__module__', "dex_connectors.mailgun.mailgunmock")

def send_message_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(id='<20261116.example@example.test>'))

setattr(send_message_sent_default, '__module__', "dex_connectors.mailgun.mailgunmock")


class Mock:

    def __init__(self, connection_name: str = "mailgun") -> None:
        self.get_events_script: Query[GetEventsInput, EventsOutput] = Query(GET_EVENTS_DEFINITION)
        self.get_events_script.default(get_events_listed_default())
        self.list_domains_script: Query[ListDomainsInput, DomainsOutput] = Query(LIST_DOMAINS_DEFINITION)
        self.list_domains_script.default(list_domains_listed_default())
        self.send_message_script: Mutation[SendMessageInput, SentMessage] = Mutation(SEND_MESSAGE_DEFINITION)
        self.send_message_script.default(send_message_sent_default())
        self._connection = new_connection_with_operations(
            get_events=self.get_events_script,
            list_domains=self.list_domains_script,
            send_message=self.send_message_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.mailgun.mailgunmock")

__all__ = [
    "Mock",
    "get_events_listed",
    "get_events_provider_rejected",
    "get_events_invalid_response",
    "get_events_defect",
    "get_events_retry",
    "get_events_listed_default",
    "list_domains_listed",
    "list_domains_provider_rejected",
    "list_domains_invalid_response",
    "list_domains_defect",
    "list_domains_retry",
    "list_domains_listed_default",
    "send_message_sent",
    "send_message_provider_rejected",
    "send_message_uncertain",
    "send_message_defect",
    "send_message_retry",
    "send_message_sent_default",
]
