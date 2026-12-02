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


# ListOrganizationsInput selects a one-based page; zero defaults to the first page.
@dataclass(frozen=True, slots=True)
class ListOrganizationsInput:
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListOrganizationsInput, '__module__', 'dex_connectors.eventbrite.models')


# OrganizationMetadata identifies an organization without member details.
@dataclass(frozen=True, slots=True)
class OrganizationMetadata:
    id: str = ''
    name: str = ''


setattr(OrganizationMetadata, '__module__', 'dex_connectors.eventbrite.models')


# OrganizationsPage is one page of organizations visible to the connected account.
@dataclass(frozen=True, slots=True)
class OrganizationsPage:
    organizations: tuple[OrganizationMetadata, ...] = ()
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    page_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'organizations', _replace_nil_slices(self.organizations, 1))


OrganizationsPage.__annotations__['organizations'] = tuple[OrganizationMetadata, ...] | None
OrganizationsPage.__dataclass_fields__['organizations'].type = tuple[OrganizationMetadata, ...] | None
setattr(OrganizationsPage, '__module__', 'dex_connectors.eventbrite.models')


# ListEventsInput selects one organization's one-based event page.
@dataclass(frozen=True, slots=True)
class ListEventsInput:
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListEventsInput, '__module__', 'dex_connectors.eventbrite.models')


# EventMetadata contains an event's identity, name, and status.
@dataclass(frozen=True, slots=True)
class EventMetadata:
    id: str = ''
    name: str = ''
    status: str = ''


setattr(EventMetadata, '__module__', 'dex_connectors.eventbrite.models')


# EventsPage is one page of an organization's events.
@dataclass(frozen=True, slots=True)
class EventsPage:
    events: tuple[EventMetadata, ...] = ()
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    page_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'events', _replace_nil_slices(self.events, 1))


EventsPage.__annotations__['events'] = tuple[EventMetadata, ...] | None
EventsPage.__dataclass_fields__['events'].type = tuple[EventMetadata, ...] | None
setattr(EventsPage, '__module__', 'dex_connectors.eventbrite.models')


# GetAttendeeInput selects an attendee within an event.
@dataclass(frozen=True, slots=True)
class GetAttendeeInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    attendee_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'attendeeId'})


setattr(GetAttendeeInput, '__module__', 'dex_connectors.eventbrite.models')


# AttendeeMetadata excludes the attendee profile, answers, barcode, and email.
@dataclass(frozen=True, slots=True)
class AttendeeMetadata:
    id: str = ''
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    status: str = ''
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})


setattr(AttendeeMetadata, '__module__', 'dex_connectors.eventbrite.models')


# GetEventInput selects one Eventbrite event by numeric ID.
@dataclass(frozen=True, slots=True)
class GetEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(GetEventInput, '__module__', 'dex_connectors.eventbrite.models')


# PublishEventInput selects the draft event to publish.
@dataclass(frozen=True, slots=True)
class PublishEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(PublishEventInput, '__module__', 'dex_connectors.eventbrite.models')


# CreateEventInput describes one new Eventbrite draft. StartUTC and EndUTC use RFC 3339 UTC;
# Timezone is an IANA name, and Currency is an ISO 4217 code.
@dataclass(frozen=True, slots=True)
class CreateEventInput:
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})
    name: str = ''
    start_utc: str = _dataclass_field(default='', metadata={'dex_json_name': 'startUtc'})
    end_utc: str = _dataclass_field(default='', metadata={'dex_json_name': 'endUtc'})
    timezone: str = ''
    currency: str = ''


setattr(CreateEventInput, '__module__', 'dex_connectors.eventbrite.models')


# CopyEventInput selects an event whose configuration will be copied into a new draft.
@dataclass(frozen=True, slots=True)
class CopyEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(CopyEventInput, '__module__', 'dex_connectors.eventbrite.models')


# UpdateEventInput replaces one event's name with the supplied plain text.
@dataclass(frozen=True, slots=True)
class UpdateEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    name: str = ''


setattr(UpdateEventInput, '__module__', 'dex_connectors.eventbrite.models')


# UnpublishEventInput selects a live event to move back to draft.
@dataclass(frozen=True, slots=True)
class UnpublishEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(UnpublishEventInput, '__module__', 'dex_connectors.eventbrite.models')


# CancelEventInput selects an event to cancel.
@dataclass(frozen=True, slots=True)
class CancelEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(CancelEventInput, '__module__', 'dex_connectors.eventbrite.models')


# DeleteEventInput selects an event to remove.
@dataclass(frozen=True, slots=True)
class DeleteEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(DeleteEventInput, '__module__', 'dex_connectors.eventbrite.models')


# DeletedEvent confirms that an event ID is absent.
@dataclass(frozen=True, slots=True)
class DeletedEvent:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    deleted: bool = False


setattr(DeletedEvent, '__module__', 'dex_connectors.eventbrite.models')


# ListAttendeesByEventInput selects a one-based attendee page for one event.
@dataclass(frozen=True, slots=True)
class ListAttendeesByEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAttendeesByEventInput, '__module__', 'dex_connectors.eventbrite.models')


# AttendeesPage contains attendee identities without profiles, answers, barcodes, or email.
@dataclass(frozen=True, slots=True)
class AttendeesPage:
    attendees: tuple[AttendeeMetadata, ...] = ()
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    page_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'attendees', _replace_nil_slices(self.attendees, 1))


AttendeesPage.__annotations__['attendees'] = tuple[AttendeeMetadata, ...] | None
AttendeesPage.__dataclass_fields__['attendees'].type = tuple[AttendeeMetadata, ...] | None
setattr(AttendeesPage, '__module__', 'dex_connectors.eventbrite.models')


# ListAttendeesByOrganizationInput selects a one-based attendee page across an organization.
@dataclass(frozen=True, slots=True)
class ListAttendeesByOrganizationInput:
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAttendeesByOrganizationInput, '__module__', 'dex_connectors.eventbrite.models')


# GetOrderInput selects one order by numeric Eventbrite ID.
@dataclass(frozen=True, slots=True)
class GetOrderInput:
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})


setattr(GetOrderInput, '__module__', 'dex_connectors.eventbrite.models')


# OrderMetadata excludes the purchaser's name, email, payment details, and answers.
@dataclass(frozen=True, slots=True)
class OrderMetadata:
    id: str = ''
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    status: str = ''
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})


setattr(OrderMetadata, '__module__', 'dex_connectors.eventbrite.models')


# ListOrdersByEventInput selects a one-based order page for one event.
@dataclass(frozen=True, slots=True)
class ListOrdersByEventInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListOrdersByEventInput, '__module__', 'dex_connectors.eventbrite.models')


# OrdersPage contains order identities without purchaser or payment details.
@dataclass(frozen=True, slots=True)
class OrdersPage:
    orders: tuple[OrderMetadata, ...] = ()
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    page_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'orders', _replace_nil_slices(self.orders, 1))


OrdersPage.__annotations__['orders'] = tuple[OrderMetadata, ...] | None
OrdersPage.__dataclass_fields__['orders'].type = tuple[OrderMetadata, ...] | None
setattr(OrdersPage, '__module__', 'dex_connectors.eventbrite.models')


# ListOrdersByOrganizationInput selects a one-based order page across an organization.
@dataclass(frozen=True, slots=True)
class ListOrdersByOrganizationInput:
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListOrdersByOrganizationInput, '__module__', 'dex_connectors.eventbrite.models')


# GetTicketClassInput identifies one ticket class within an event.
@dataclass(frozen=True, slots=True)
class GetTicketClassInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    ticket_class_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'ticketClassId'})


setattr(GetTicketClassInput, '__module__', 'dex_connectors.eventbrite.models')


# TicketClassMetadata contains a ticket class's public identity and capacity.
@dataclass(frozen=True, slots=True)
class TicketClassMetadata:
    id: str = ''
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    name: str = ''
    quantity_total: int = _dataclass_field(default=0, metadata={'dex_json_name': 'quantityTotal'})


setattr(TicketClassMetadata, '__module__', 'dex_connectors.eventbrite.models')


# ListTicketClassesInput selects a one-based page of an event's ticket classes.
@dataclass(frozen=True, slots=True)
class ListTicketClassesInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListTicketClassesInput, '__module__', 'dex_connectors.eventbrite.models')


# TicketClassesPage contains one page of ticket classes.
@dataclass(frozen=True, slots=True)
class TicketClassesPage:
    ticket_classes: tuple[TicketClassMetadata, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'ticketClasses'})
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    page_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ticket_classes', _replace_nil_slices(self.ticket_classes, 1))


TicketClassesPage.__annotations__['ticket_classes'] = tuple[TicketClassMetadata, ...] | None
TicketClassesPage.__dataclass_fields__['ticket_classes'].type = tuple[TicketClassMetadata, ...] | None
setattr(TicketClassesPage, '__module__', 'dex_connectors.eventbrite.models')


# UpdateTicketClassInput replaces a ticket class name with plain text.
@dataclass(frozen=True, slots=True)
class UpdateTicketClassInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    ticket_class_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'ticketClassId'})
    name: str = ''


setattr(UpdateTicketClassInput, '__module__', 'dex_connectors.eventbrite.models')


# CreateTicketClassInput describes one free ticket class and its total capacity.
@dataclass(frozen=True, slots=True)
class CreateTicketClassInput:
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    name: str = ''
    quantity_total: int = _dataclass_field(default=0, metadata={'dex_json_name': 'quantityTotal'})


setattr(CreateTicketClassInput, '__module__', 'dex_connectors.eventbrite.models')
