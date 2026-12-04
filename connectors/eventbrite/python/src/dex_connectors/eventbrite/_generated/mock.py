# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AttendeeMetadata, AttendeesPage, CancelEventInput, CopyEventInput, CreateEventInput, CreateTicketClassInput, DeleteEventInput, DeletedEvent, EventMetadata, EventsPage, GetAttendeeInput, GetEventInput, GetOrderInput, GetTicketClassInput, ListAttendeesByEventInput, ListAttendeesByOrganizationInput, ListEventsInput, ListOrdersByEventInput, ListOrdersByOrganizationInput, ListOrganizationsInput, ListTicketClassesInput, OrderMetadata, OrdersPage, OrganizationMetadata, OrganizationsPage, PublishEventInput, TicketClassMetadata, TicketClassesPage, UnpublishEventInput, UpdateEventInput, UpdateTicketClassInput
from .definitions import CONNECTOR_ID, CANCELED, CANCEL_EVENT_DEFINITION, COPIED, COPY_EVENT_DEFINITION, CREATED, CREATE_EVENT_DEFINITION, CREATE_TICKET_CLASS_DEFINITION, DEFECT, DELETED, DELETE_EVENT_DEFINITION, FOUND, GET_ATTENDEE_DEFINITION, GET_EVENT_DEFINITION, GET_ORDER_DEFINITION, GET_TICKET_CLASS_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ATTENDEES_BY_EVENT_DEFINITION, LIST_ATTENDEES_BY_ORGANIZATION_DEFINITION, LIST_EVENTS_DEFINITION, LIST_ORDERS_BY_EVENT_DEFINITION, LIST_ORDERS_BY_ORGANIZATION_DEFINITION, LIST_ORGANIZATIONS_DEFINITION, LIST_TICKET_CLASSES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PUBLISHED, PUBLISH_EVENT_DEFINITION, UNCERTAIN, UNPUBLISHED, UNPUBLISH_EVENT_DEFINITION, UPDATED, UPDATE_EVENT_DEFINITION, UPDATE_TICKET_CLASS_DEFINITION

def list_organizations_listed(value: OrganizationsPage, failure: Failure | None = None) -> Case[OrganizationsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_organizations_listed, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_organizations_provider_rejected(value: OrganizationsPage, failure: Failure | None = None) -> Case[OrganizationsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_organizations_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_organizations_invalid_response(value: OrganizationsPage, failure: Failure | None = None) -> Case[OrganizationsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_organizations_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_organizations_defect(value: OrganizationsPage, failure: Failure | None = None) -> Case[OrganizationsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_organizations_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_organizations_retry(failure: Failure, after_seconds: float = 0) -> Case[OrganizationsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_organizations_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_organizations_listed_default() -> Case[OrganizationsPage]:
    return Case.branch_result(LISTED, OrganizationsPage(organizations=(OrganizationMetadata(id='12345', name='Example organization'),), page_number=1, page_count=1))

setattr(list_organizations_listed_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_events_listed(value: EventsPage, failure: Failure | None = None) -> Case[EventsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_events_listed, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_events_not_found(value: EventsPage, failure: Failure | None = None) -> Case[EventsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_events_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_events_provider_rejected(value: EventsPage, failure: Failure | None = None) -> Case[EventsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_events_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_events_invalid_response(value: EventsPage, failure: Failure | None = None) -> Case[EventsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_events_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_events_defect(value: EventsPage, failure: Failure | None = None) -> Case[EventsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_events_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_events_retry(failure: Failure, after_seconds: float = 0) -> Case[EventsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_events_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_events_listed_default() -> Case[EventsPage]:
    return Case.branch_result(LISTED, EventsPage(events=(EventMetadata(id='67890', name='Example event', status='live'),), page_number=1, page_count=1))

setattr(list_events_listed_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_attendee_found(value: AttendeeMetadata, failure: Failure | None = None) -> Case[AttendeeMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_attendee_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_attendee_not_found(value: AttendeeMetadata, failure: Failure | None = None) -> Case[AttendeeMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_attendee_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_attendee_provider_rejected(value: AttendeeMetadata, failure: Failure | None = None) -> Case[AttendeeMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_attendee_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_attendee_invalid_response(value: AttendeeMetadata, failure: Failure | None = None) -> Case[AttendeeMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_attendee_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_attendee_defect(value: AttendeeMetadata, failure: Failure | None = None) -> Case[AttendeeMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_attendee_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_attendee_retry(failure: Failure, after_seconds: float = 0) -> Case[AttendeeMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_attendee_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_attendee_found_default() -> Case[AttendeeMetadata]:
    return Case.branch_result(FOUND, AttendeeMetadata(id='13579', event_id='67890', status='attending', created_at='2026-11-07T10:00:00Z'))

setattr(get_attendee_found_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_event_found(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_event_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_event_not_found(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_event_provider_rejected(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_event_invalid_response(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_event_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_event_defect(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_event_found_default() -> Case[EventMetadata]:
    return Case.branch_result(FOUND, EventMetadata(id='67890', name='Example event', status='live'))

setattr(get_event_found_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def publish_event_published(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PUBLISHED, value, failure)

setattr(publish_event_published, '__module__', "dex_connectors.eventbrite.eventbritemock")

def publish_event_not_found(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(publish_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def publish_event_provider_rejected(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def publish_event_invalid_response(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(publish_event_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def publish_event_defect(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def publish_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventMetadata]:
    return Case.retry(failure, after_seconds)

setattr(publish_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def publish_event_published_default() -> Case[EventMetadata]:
    return Case.branch_result(PUBLISHED, EventMetadata(id='67890', name='Example event', status='live'))

setattr(publish_event_published_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_event_created(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_event_created, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_event_provider_rejected(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_event_uncertain(value: EventMetadata, failure: Failure) -> Case[EventMetadata]:
    return Case.uncertain(value, failure)

setattr(create_event_uncertain, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_event_defect(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_event_created_default() -> Case[EventMetadata]:
    return Case.branch_result(CREATED, EventMetadata(id='67890', name='Example event', status='draft'))

setattr(create_event_created_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def copy_event_copied(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(COPIED, value, failure)

setattr(copy_event_copied, '__module__', "dex_connectors.eventbrite.eventbritemock")

def copy_event_not_found(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(copy_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def copy_event_provider_rejected(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(copy_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def copy_event_uncertain(value: EventMetadata, failure: Failure) -> Case[EventMetadata]:
    return Case.uncertain(value, failure)

setattr(copy_event_uncertain, '__module__', "dex_connectors.eventbrite.eventbritemock")

def copy_event_defect(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(copy_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def copy_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventMetadata]:
    return Case.retry(failure, after_seconds)

setattr(copy_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def copy_event_copied_default() -> Case[EventMetadata]:
    return Case.branch_result(COPIED, EventMetadata(id='67891', name='Example event copy', status='draft'))

setattr(copy_event_copied_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_event_updated(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_event_updated, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_event_not_found(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_event_provider_rejected(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_event_invalid_response(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_event_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_event_defect(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_event_updated_default() -> Case[EventMetadata]:
    return Case.branch_result(UPDATED, EventMetadata(id='67890', name='New event name', status='draft'))

setattr(update_event_updated_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def unpublish_event_unpublished(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(UNPUBLISHED, value, failure)

setattr(unpublish_event_unpublished, '__module__', "dex_connectors.eventbrite.eventbritemock")

def unpublish_event_not_found(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(unpublish_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def unpublish_event_provider_rejected(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unpublish_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def unpublish_event_invalid_response(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(unpublish_event_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def unpublish_event_defect(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unpublish_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def unpublish_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventMetadata]:
    return Case.retry(failure, after_seconds)

setattr(unpublish_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def unpublish_event_unpublished_default() -> Case[EventMetadata]:
    return Case.branch_result(UNPUBLISHED, EventMetadata(id='67890', name='Example event', status='draft'))

setattr(unpublish_event_unpublished_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def cancel_event_canceled(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(CANCELED, value, failure)

setattr(cancel_event_canceled, '__module__', "dex_connectors.eventbrite.eventbritemock")

def cancel_event_not_found(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def cancel_event_provider_rejected(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def cancel_event_invalid_response(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_event_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def cancel_event_defect(value: EventMetadata, failure: Failure | None = None) -> Case[EventMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def cancel_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventMetadata]:
    return Case.retry(failure, after_seconds)

setattr(cancel_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def cancel_event_canceled_default() -> Case[EventMetadata]:
    return Case.branch_result(CANCELED, EventMetadata(id='67890', name='Example event', status='canceled'))

setattr(cancel_event_canceled_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def delete_event_deleted(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_event_deleted, '__module__', "dex_connectors.eventbrite.eventbritemock")

def delete_event_provider_rejected(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def delete_event_defect(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def delete_event_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedEvent]:
    return Case.retry(failure, after_seconds)

setattr(delete_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def delete_event_deleted_default() -> Case[DeletedEvent]:
    return Case.branch_result(DELETED, DeletedEvent(event_id='67890', deleted=True))

setattr(delete_event_deleted_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_event_listed(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_attendees_by_event_listed, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_event_not_found(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_attendees_by_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_event_provider_rejected(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_attendees_by_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_event_invalid_response(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_attendees_by_event_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_event_defect(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_attendees_by_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_event_retry(failure: Failure, after_seconds: float = 0) -> Case[AttendeesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_attendees_by_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_event_listed_default() -> Case[AttendeesPage]:
    return Case.branch_result(LISTED, AttendeesPage(attendees=(AttendeeMetadata(id='13579', event_id='67890', status='attending', created_at='2026-11-07T10:00:00Z'),), page_number=1, page_count=1))

setattr(list_attendees_by_event_listed_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_organization_listed(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_attendees_by_organization_listed, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_organization_not_found(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_attendees_by_organization_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_organization_provider_rejected(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_attendees_by_organization_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_organization_invalid_response(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_attendees_by_organization_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_organization_defect(value: AttendeesPage, failure: Failure | None = None) -> Case[AttendeesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_attendees_by_organization_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[AttendeesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_attendees_by_organization_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_attendees_by_organization_listed_default() -> Case[AttendeesPage]:
    return Case.branch_result(LISTED, AttendeesPage(attendees=(AttendeeMetadata(id='13579', event_id='67890', status='attending', created_at='2026-11-07T10:00:00Z'),), page_number=1, page_count=1))

setattr(list_attendees_by_organization_listed_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_order_found(value: OrderMetadata, failure: Failure | None = None) -> Case[OrderMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_order_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_order_not_found(value: OrderMetadata, failure: Failure | None = None) -> Case[OrderMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_order_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_order_provider_rejected(value: OrderMetadata, failure: Failure | None = None) -> Case[OrderMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_order_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_order_invalid_response(value: OrderMetadata, failure: Failure | None = None) -> Case[OrderMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_order_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_order_defect(value: OrderMetadata, failure: Failure | None = None) -> Case[OrderMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_order_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_order_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_order_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_order_found_default() -> Case[OrderMetadata]:
    return Case.branch_result(FOUND, OrderMetadata(id='24680', event_id='67890', status='placed', created_at='2026-11-07T10:00:00Z'))

setattr(get_order_found_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_event_listed(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_orders_by_event_listed, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_event_not_found(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_orders_by_event_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_event_provider_rejected(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_orders_by_event_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_event_invalid_response(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_orders_by_event_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_event_defect(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_orders_by_event_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_event_retry(failure: Failure, after_seconds: float = 0) -> Case[OrdersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_orders_by_event_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_event_listed_default() -> Case[OrdersPage]:
    return Case.branch_result(LISTED, OrdersPage(orders=(OrderMetadata(id='24680', event_id='67890', status='placed', created_at='2026-11-07T10:00:00Z'),), page_number=1, page_count=1))

setattr(list_orders_by_event_listed_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_organization_listed(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_orders_by_organization_listed, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_organization_not_found(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_orders_by_organization_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_organization_provider_rejected(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_orders_by_organization_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_organization_invalid_response(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_orders_by_organization_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_organization_defect(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_orders_by_organization_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[OrdersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_orders_by_organization_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_orders_by_organization_listed_default() -> Case[OrdersPage]:
    return Case.branch_result(LISTED, OrdersPage(orders=(OrderMetadata(id='24680', event_id='67890', status='placed', created_at='2026-11-07T10:00:00Z'),), page_number=1, page_count=1))

setattr(list_orders_by_organization_listed_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_ticket_class_found(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ticket_class_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_ticket_class_not_found(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ticket_class_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_ticket_class_provider_rejected(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ticket_class_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_ticket_class_invalid_response(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ticket_class_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_ticket_class_defect(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ticket_class_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_ticket_class_retry(failure: Failure, after_seconds: float = 0) -> Case[TicketClassMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_ticket_class_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def get_ticket_class_found_default() -> Case[TicketClassMetadata]:
    return Case.branch_result(FOUND, TicketClassMetadata(id='13579', event_id='67890', name='General Admission', quantity_total=100))

setattr(get_ticket_class_found_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_ticket_classes_listed(value: TicketClassesPage, failure: Failure | None = None) -> Case[TicketClassesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ticket_classes_listed, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_ticket_classes_not_found(value: TicketClassesPage, failure: Failure | None = None) -> Case[TicketClassesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_ticket_classes_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_ticket_classes_provider_rejected(value: TicketClassesPage, failure: Failure | None = None) -> Case[TicketClassesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ticket_classes_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_ticket_classes_invalid_response(value: TicketClassesPage, failure: Failure | None = None) -> Case[TicketClassesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ticket_classes_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_ticket_classes_defect(value: TicketClassesPage, failure: Failure | None = None) -> Case[TicketClassesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ticket_classes_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_ticket_classes_retry(failure: Failure, after_seconds: float = 0) -> Case[TicketClassesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ticket_classes_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def list_ticket_classes_listed_default() -> Case[TicketClassesPage]:
    return Case.branch_result(LISTED, TicketClassesPage(ticket_classes=(TicketClassMetadata(id='13579', event_id='67890', name='General Admission', quantity_total=100),), page_number=1, page_count=1))

setattr(list_ticket_classes_listed_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_ticket_class_updated(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_ticket_class_updated, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_ticket_class_not_found(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_ticket_class_not_found, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_ticket_class_provider_rejected(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_ticket_class_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_ticket_class_invalid_response(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_ticket_class_invalid_response, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_ticket_class_defect(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_ticket_class_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_ticket_class_retry(failure: Failure, after_seconds: float = 0) -> Case[TicketClassMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_ticket_class_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def update_ticket_class_updated_default() -> Case[TicketClassMetadata]:
    return Case.branch_result(UPDATED, TicketClassMetadata(id='13579', event_id='67890', name='VIP Admission', quantity_total=100))

setattr(update_ticket_class_updated_default, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_ticket_class_created(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_ticket_class_created, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_ticket_class_provider_rejected(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_ticket_class_provider_rejected, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_ticket_class_uncertain(value: TicketClassMetadata, failure: Failure) -> Case[TicketClassMetadata]:
    return Case.uncertain(value, failure)

setattr(create_ticket_class_uncertain, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_ticket_class_defect(value: TicketClassMetadata, failure: Failure | None = None) -> Case[TicketClassMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_ticket_class_defect, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_ticket_class_retry(failure: Failure, after_seconds: float = 0) -> Case[TicketClassMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_ticket_class_retry, '__module__', "dex_connectors.eventbrite.eventbritemock")

def create_ticket_class_created_default() -> Case[TicketClassMetadata]:
    return Case.branch_result(CREATED, TicketClassMetadata(id='13579', event_id='67890', name='General Admission', quantity_total=100))

setattr(create_ticket_class_created_default, '__module__', "dex_connectors.eventbrite.eventbritemock")


class Mock:

    def __init__(self, connection_name: str = "eventbrite") -> None:
        self.list_organizations_script: Query[ListOrganizationsInput, OrganizationsPage] = Query(LIST_ORGANIZATIONS_DEFINITION)
        self.list_organizations_script.default(list_organizations_listed_default())
        self.list_events_script: Query[ListEventsInput, EventsPage] = Query(LIST_EVENTS_DEFINITION)
        self.list_events_script.default(list_events_listed_default())
        self.get_attendee_script: Query[GetAttendeeInput, AttendeeMetadata] = Query(GET_ATTENDEE_DEFINITION)
        self.get_attendee_script.default(get_attendee_found_default())
        self.get_event_script: Query[GetEventInput, EventMetadata] = Query(GET_EVENT_DEFINITION)
        self.get_event_script.default(get_event_found_default())
        self.publish_event_script: Mutation[PublishEventInput, EventMetadata] = Mutation(PUBLISH_EVENT_DEFINITION)
        self.publish_event_script.default(publish_event_published_default())
        self.create_event_script: Mutation[CreateEventInput, EventMetadata] = Mutation(CREATE_EVENT_DEFINITION)
        self.create_event_script.default(create_event_created_default())
        self.copy_event_script: Mutation[CopyEventInput, EventMetadata] = Mutation(COPY_EVENT_DEFINITION)
        self.copy_event_script.default(copy_event_copied_default())
        self.update_event_script: Mutation[UpdateEventInput, EventMetadata] = Mutation(UPDATE_EVENT_DEFINITION)
        self.update_event_script.default(update_event_updated_default())
        self.unpublish_event_script: Mutation[UnpublishEventInput, EventMetadata] = Mutation(UNPUBLISH_EVENT_DEFINITION)
        self.unpublish_event_script.default(unpublish_event_unpublished_default())
        self.cancel_event_script: Mutation[CancelEventInput, EventMetadata] = Mutation(CANCEL_EVENT_DEFINITION)
        self.cancel_event_script.default(cancel_event_canceled_default())
        self.delete_event_script: Mutation[DeleteEventInput, DeletedEvent] = Mutation(DELETE_EVENT_DEFINITION)
        self.delete_event_script.default(delete_event_deleted_default())
        self.list_attendees_by_event_script: Query[ListAttendeesByEventInput, AttendeesPage] = Query(LIST_ATTENDEES_BY_EVENT_DEFINITION)
        self.list_attendees_by_event_script.default(list_attendees_by_event_listed_default())
        self.list_attendees_by_organization_script: Query[ListAttendeesByOrganizationInput, AttendeesPage] = Query(LIST_ATTENDEES_BY_ORGANIZATION_DEFINITION)
        self.list_attendees_by_organization_script.default(list_attendees_by_organization_listed_default())
        self.get_order_script: Query[GetOrderInput, OrderMetadata] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_found_default())
        self.list_orders_by_event_script: Query[ListOrdersByEventInput, OrdersPage] = Query(LIST_ORDERS_BY_EVENT_DEFINITION)
        self.list_orders_by_event_script.default(list_orders_by_event_listed_default())
        self.list_orders_by_organization_script: Query[ListOrdersByOrganizationInput, OrdersPage] = Query(LIST_ORDERS_BY_ORGANIZATION_DEFINITION)
        self.list_orders_by_organization_script.default(list_orders_by_organization_listed_default())
        self.get_ticket_class_script: Query[GetTicketClassInput, TicketClassMetadata] = Query(GET_TICKET_CLASS_DEFINITION)
        self.get_ticket_class_script.default(get_ticket_class_found_default())
        self.list_ticket_classes_script: Query[ListTicketClassesInput, TicketClassesPage] = Query(LIST_TICKET_CLASSES_DEFINITION)
        self.list_ticket_classes_script.default(list_ticket_classes_listed_default())
        self.update_ticket_class_script: Mutation[UpdateTicketClassInput, TicketClassMetadata] = Mutation(UPDATE_TICKET_CLASS_DEFINITION)
        self.update_ticket_class_script.default(update_ticket_class_updated_default())
        self.create_ticket_class_script: Mutation[CreateTicketClassInput, TicketClassMetadata] = Mutation(CREATE_TICKET_CLASS_DEFINITION)
        self.create_ticket_class_script.default(create_ticket_class_created_default())
        self._connection = new_connection_with_operations(
            list_organizations=self.list_organizations_script,
            list_events=self.list_events_script,
            get_attendee=self.get_attendee_script,
            get_event=self.get_event_script,
            publish_event=self.publish_event_script,
            create_event=self.create_event_script,
            copy_event=self.copy_event_script,
            update_event=self.update_event_script,
            unpublish_event=self.unpublish_event_script,
            cancel_event=self.cancel_event_script,
            delete_event=self.delete_event_script,
            list_attendees_by_event=self.list_attendees_by_event_script,
            list_attendees_by_organization=self.list_attendees_by_organization_script,
            get_order=self.get_order_script,
            list_orders_by_event=self.list_orders_by_event_script,
            list_orders_by_organization=self.list_orders_by_organization_script,
            get_ticket_class=self.get_ticket_class_script,
            list_ticket_classes=self.list_ticket_classes_script,
            update_ticket_class=self.update_ticket_class_script,
            create_ticket_class=self.create_ticket_class_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.eventbrite.eventbritemock")

__all__ = [
    "Mock",
    "list_organizations_listed",
    "list_organizations_provider_rejected",
    "list_organizations_invalid_response",
    "list_organizations_defect",
    "list_organizations_retry",
    "list_organizations_listed_default",
    "list_events_listed",
    "list_events_not_found",
    "list_events_provider_rejected",
    "list_events_invalid_response",
    "list_events_defect",
    "list_events_retry",
    "list_events_listed_default",
    "get_attendee_found",
    "get_attendee_not_found",
    "get_attendee_provider_rejected",
    "get_attendee_invalid_response",
    "get_attendee_defect",
    "get_attendee_retry",
    "get_attendee_found_default",
    "get_event_found",
    "get_event_not_found",
    "get_event_provider_rejected",
    "get_event_invalid_response",
    "get_event_defect",
    "get_event_retry",
    "get_event_found_default",
    "publish_event_published",
    "publish_event_not_found",
    "publish_event_provider_rejected",
    "publish_event_invalid_response",
    "publish_event_defect",
    "publish_event_retry",
    "publish_event_published_default",
    "create_event_created",
    "create_event_provider_rejected",
    "create_event_uncertain",
    "create_event_defect",
    "create_event_retry",
    "create_event_created_default",
    "copy_event_copied",
    "copy_event_not_found",
    "copy_event_provider_rejected",
    "copy_event_uncertain",
    "copy_event_defect",
    "copy_event_retry",
    "copy_event_copied_default",
    "update_event_updated",
    "update_event_not_found",
    "update_event_provider_rejected",
    "update_event_invalid_response",
    "update_event_defect",
    "update_event_retry",
    "update_event_updated_default",
    "unpublish_event_unpublished",
    "unpublish_event_not_found",
    "unpublish_event_provider_rejected",
    "unpublish_event_invalid_response",
    "unpublish_event_defect",
    "unpublish_event_retry",
    "unpublish_event_unpublished_default",
    "cancel_event_canceled",
    "cancel_event_not_found",
    "cancel_event_provider_rejected",
    "cancel_event_invalid_response",
    "cancel_event_defect",
    "cancel_event_retry",
    "cancel_event_canceled_default",
    "delete_event_deleted",
    "delete_event_provider_rejected",
    "delete_event_defect",
    "delete_event_retry",
    "delete_event_deleted_default",
    "list_attendees_by_event_listed",
    "list_attendees_by_event_not_found",
    "list_attendees_by_event_provider_rejected",
    "list_attendees_by_event_invalid_response",
    "list_attendees_by_event_defect",
    "list_attendees_by_event_retry",
    "list_attendees_by_event_listed_default",
    "list_attendees_by_organization_listed",
    "list_attendees_by_organization_not_found",
    "list_attendees_by_organization_provider_rejected",
    "list_attendees_by_organization_invalid_response",
    "list_attendees_by_organization_defect",
    "list_attendees_by_organization_retry",
    "list_attendees_by_organization_listed_default",
    "get_order_found",
    "get_order_not_found",
    "get_order_provider_rejected",
    "get_order_invalid_response",
    "get_order_defect",
    "get_order_retry",
    "get_order_found_default",
    "list_orders_by_event_listed",
    "list_orders_by_event_not_found",
    "list_orders_by_event_provider_rejected",
    "list_orders_by_event_invalid_response",
    "list_orders_by_event_defect",
    "list_orders_by_event_retry",
    "list_orders_by_event_listed_default",
    "list_orders_by_organization_listed",
    "list_orders_by_organization_not_found",
    "list_orders_by_organization_provider_rejected",
    "list_orders_by_organization_invalid_response",
    "list_orders_by_organization_defect",
    "list_orders_by_organization_retry",
    "list_orders_by_organization_listed_default",
    "get_ticket_class_found",
    "get_ticket_class_not_found",
    "get_ticket_class_provider_rejected",
    "get_ticket_class_invalid_response",
    "get_ticket_class_defect",
    "get_ticket_class_retry",
    "get_ticket_class_found_default",
    "list_ticket_classes_listed",
    "list_ticket_classes_not_found",
    "list_ticket_classes_provider_rejected",
    "list_ticket_classes_invalid_response",
    "list_ticket_classes_defect",
    "list_ticket_classes_retry",
    "list_ticket_classes_listed_default",
    "update_ticket_class_updated",
    "update_ticket_class_not_found",
    "update_ticket_class_provider_rejected",
    "update_ticket_class_invalid_response",
    "update_ticket_class_defect",
    "update_ticket_class_retry",
    "update_ticket_class_updated_default",
    "create_ticket_class_created",
    "create_ticket_class_provider_rejected",
    "create_ticket_class_uncertain",
    "create_ticket_class_defect",
    "create_ticket_class_retry",
    "create_ticket_class_created_default",
]
