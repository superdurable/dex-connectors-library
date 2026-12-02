# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_EVENT_DEFINITION, COPY_EVENT_DEFINITION, CREATE_EVENT_DEFINITION, CREATE_TICKET_CLASS_DEFINITION, DELETE_EVENT_DEFINITION, GET_ATTENDEE_DEFINITION, GET_EVENT_DEFINITION, GET_ORDER_DEFINITION, GET_TICKET_CLASS_DEFINITION, LIST_ATTENDEES_BY_EVENT_DEFINITION, LIST_ATTENDEES_BY_ORGANIZATION_DEFINITION, LIST_EVENTS_DEFINITION, LIST_ORDERS_BY_EVENT_DEFINITION, LIST_ORDERS_BY_ORGANIZATION_DEFINITION, LIST_ORGANIZATIONS_DEFINITION, LIST_TICKET_CLASSES_DEFINITION, PUBLISH_EVENT_DEFINITION, UNPUBLISH_EVENT_DEFINITION, UPDATE_EVENT_DEFINITION, UPDATE_TICKET_CLASS_DEFINITION
from ..models import AttendeeMetadata, AttendeesPage, CancelEventInput, CopyEventInput, CreateEventInput, CreateTicketClassInput, DeleteEventInput, DeletedEvent, EventMetadata, EventsPage, GetAttendeeInput, GetEventInput, GetOrderInput, GetTicketClassInput, ListAttendeesByEventInput, ListAttendeesByOrganizationInput, ListEventsInput, ListOrdersByEventInput, ListOrdersByOrganizationInput, ListOrganizationsInput, ListTicketClassesInput, OrderMetadata, OrdersPage, OrganizationsPage, PublishEventInput, TicketClassMetadata, TicketClassesPage, UnpublishEventInput, UpdateEventInput, UpdateTicketClassInput

class Connection:

    __slots__ = ('_list_organizations', '_list_events', '_get_attendee', '_get_event', '_publish_event', '_create_event', '_copy_event', '_update_event', '_unpublish_event', '_cancel_event', '_delete_event', '_list_attendees_by_event', '_list_attendees_by_organization', '_get_order', '_list_orders_by_event', '_list_orders_by_organization', '_get_ticket_class', '_list_ticket_classes', '_update_ticket_class', '_create_ticket_class', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_organizations: Query[ListOrganizationsInput, OrganizationsPage],
        list_events: Query[ListEventsInput, EventsPage],
        get_attendee: Query[GetAttendeeInput, AttendeeMetadata],
        get_event: Query[GetEventInput, EventMetadata],
        publish_event: Mutation[PublishEventInput, EventMetadata],
        create_event: Mutation[CreateEventInput, EventMetadata],
        copy_event: Mutation[CopyEventInput, EventMetadata],
        update_event: Mutation[UpdateEventInput, EventMetadata],
        unpublish_event: Mutation[UnpublishEventInput, EventMetadata],
        cancel_event: Mutation[CancelEventInput, EventMetadata],
        delete_event: Mutation[DeleteEventInput, DeletedEvent],
        list_attendees_by_event: Query[ListAttendeesByEventInput, AttendeesPage],
        list_attendees_by_organization: Query[ListAttendeesByOrganizationInput, AttendeesPage],
        get_order: Query[GetOrderInput, OrderMetadata],
        list_orders_by_event: Query[ListOrdersByEventInput, OrdersPage],
        list_orders_by_organization: Query[ListOrdersByOrganizationInput, OrdersPage],
        get_ticket_class: Query[GetTicketClassInput, TicketClassMetadata],
        list_ticket_classes: Query[ListTicketClassesInput, TicketClassesPage],
        update_ticket_class: Mutation[UpdateTicketClassInput, TicketClassMetadata],
        create_ticket_class: Mutation[CreateTicketClassInput, TicketClassMetadata],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_organizations is None or list_events is None or get_attendee is None or get_event is None or publish_event is None or create_event is None or copy_event is None or update_event is None or unpublish_event is None or cancel_event is None or delete_event is None or list_attendees_by_event is None or list_attendees_by_organization is None or get_order is None or list_orders_by_event is None or list_orders_by_organization is None or get_ticket_class is None or list_ticket_classes is None or update_ticket_class is None or create_ticket_class is None:
            raise ValueError("Eventbrite connection provider and operations are required")
        if list_organizations.definition().operation != LIST_ORGANIZATIONS_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if list_events.definition().operation != LIST_EVENTS_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if get_attendee.definition().operation != GET_ATTENDEE_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if get_event.definition().operation != GET_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if publish_event.definition().operation != PUBLISH_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if create_event.definition().operation != CREATE_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if copy_event.definition().operation != COPY_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if update_event.definition().operation != UPDATE_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if unpublish_event.definition().operation != UNPUBLISH_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if cancel_event.definition().operation != CANCEL_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if delete_event.definition().operation != DELETE_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if list_attendees_by_event.definition().operation != LIST_ATTENDEES_BY_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if list_attendees_by_organization.definition().operation != LIST_ATTENDEES_BY_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if list_orders_by_event.definition().operation != LIST_ORDERS_BY_EVENT_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if list_orders_by_organization.definition().operation != LIST_ORDERS_BY_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if get_ticket_class.definition().operation != GET_TICKET_CLASS_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if list_ticket_classes.definition().operation != LIST_TICKET_CLASSES_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if update_ticket_class.definition().operation != UPDATE_TICKET_CLASS_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        if create_ticket_class.definition().operation != CREATE_TICKET_CLASS_DEFINITION.operation:
            raise ValueError("Eventbrite connection operation identity differs")
        self.reference = reference
        self._list_organizations = list_organizations
        self._list_events = list_events
        self._get_attendee = get_attendee
        self._get_event = get_event
        self._publish_event = publish_event
        self._create_event = create_event
        self._copy_event = copy_event
        self._update_event = update_event
        self._unpublish_event = unpublish_event
        self._cancel_event = cancel_event
        self._delete_event = delete_event
        self._list_attendees_by_event = list_attendees_by_event
        self._list_attendees_by_organization = list_attendees_by_organization
        self._get_order = get_order
        self._list_orders_by_event = list_orders_by_event
        self._list_orders_by_organization = list_orders_by_organization
        self._get_ticket_class = get_ticket_class
        self._list_ticket_classes = list_ticket_classes
        self._update_ticket_class = update_ticket_class
        self._create_ticket_class = create_ticket_class
        self._client = client

    def list_organizations(self) -> Query[ListOrganizationsInput, OrganizationsPage]:
        return self._list_organizations

    def list_events(self) -> Query[ListEventsInput, EventsPage]:
        return self._list_events

    def get_attendee(self) -> Query[GetAttendeeInput, AttendeeMetadata]:
        return self._get_attendee

    def get_event(self) -> Query[GetEventInput, EventMetadata]:
        return self._get_event

    def publish_event(self) -> Mutation[PublishEventInput, EventMetadata]:
        return self._publish_event

    def create_event(self) -> Mutation[CreateEventInput, EventMetadata]:
        return self._create_event

    def copy_event(self) -> Mutation[CopyEventInput, EventMetadata]:
        return self._copy_event

    def update_event(self) -> Mutation[UpdateEventInput, EventMetadata]:
        return self._update_event

    def unpublish_event(self) -> Mutation[UnpublishEventInput, EventMetadata]:
        return self._unpublish_event

    def cancel_event(self) -> Mutation[CancelEventInput, EventMetadata]:
        return self._cancel_event

    def delete_event(self) -> Mutation[DeleteEventInput, DeletedEvent]:
        return self._delete_event

    def list_attendees_by_event(self) -> Query[ListAttendeesByEventInput, AttendeesPage]:
        return self._list_attendees_by_event

    def list_attendees_by_organization(self) -> Query[ListAttendeesByOrganizationInput, AttendeesPage]:
        return self._list_attendees_by_organization

    def get_order(self) -> Query[GetOrderInput, OrderMetadata]:
        return self._get_order

    def list_orders_by_event(self) -> Query[ListOrdersByEventInput, OrdersPage]:
        return self._list_orders_by_event

    def list_orders_by_organization(self) -> Query[ListOrdersByOrganizationInput, OrdersPage]:
        return self._list_orders_by_organization

    def get_ticket_class(self) -> Query[GetTicketClassInput, TicketClassMetadata]:
        return self._get_ticket_class

    def list_ticket_classes(self) -> Query[ListTicketClassesInput, TicketClassesPage]:
        return self._list_ticket_classes

    def update_ticket_class(self) -> Mutation[UpdateTicketClassInput, TicketClassMetadata]:
        return self._update_ticket_class

    def create_ticket_class(self) -> Mutation[CreateTicketClassInput, TicketClassMetadata]:
        return self._create_ticket_class

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "eventbrite.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Eventbrite connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.eventbrite.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Eventbrite client is required")
    return Connection(reference, client.list_organizations(), client.list_events(), client.get_attendee(), client.get_event(), client.publish_event(), client.create_event(), client.copy_event(), client.update_event(), client.unpublish_event(), client.cancel_event(), client.delete_event(), client.list_attendees_by_event(), client.list_attendees_by_organization(), client.get_order(), client.list_orders_by_event(), client.list_orders_by_organization(), client.get_ticket_class(), client.list_ticket_classes(), client.update_ticket_class(), client.create_ticket_class(), client)

setattr(new_connection, '__module__', 'dex_connectors.eventbrite.connection')


def new_connection_with_operations(
    list_organizations: Query[ListOrganizationsInput, OrganizationsPage],
    list_events: Query[ListEventsInput, EventsPage],
    get_attendee: Query[GetAttendeeInput, AttendeeMetadata],
    get_event: Query[GetEventInput, EventMetadata],
    publish_event: Mutation[PublishEventInput, EventMetadata],
    create_event: Mutation[CreateEventInput, EventMetadata],
    copy_event: Mutation[CopyEventInput, EventMetadata],
    update_event: Mutation[UpdateEventInput, EventMetadata],
    unpublish_event: Mutation[UnpublishEventInput, EventMetadata],
    cancel_event: Mutation[CancelEventInput, EventMetadata],
    delete_event: Mutation[DeleteEventInput, DeletedEvent],
    list_attendees_by_event: Query[ListAttendeesByEventInput, AttendeesPage],
    list_attendees_by_organization: Query[ListAttendeesByOrganizationInput, AttendeesPage],
    get_order: Query[GetOrderInput, OrderMetadata],
    list_orders_by_event: Query[ListOrdersByEventInput, OrdersPage],
    list_orders_by_organization: Query[ListOrdersByOrganizationInput, OrdersPage],
    get_ticket_class: Query[GetTicketClassInput, TicketClassMetadata],
    list_ticket_classes: Query[ListTicketClassesInput, TicketClassesPage],
    update_ticket_class: Mutation[UpdateTicketClassInput, TicketClassMetadata],
    create_ticket_class: Mutation[CreateTicketClassInput, TicketClassMetadata],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_organizations, list_events, get_attendee, get_event, publish_event, create_event, copy_event, update_event, unpublish_event, cancel_event, delete_event, list_attendees_by_event, list_attendees_by_organization, get_order, list_orders_by_event, list_orders_by_organization, get_ticket_class, list_ticket_classes, update_ticket_class, create_ticket_class)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.eventbrite.connection')


class CredentialMaterialError(ValueError):
    "Stored Eventbrite credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Eventbrite stored credential does not match the connector credential fields")
        if set(material) - set(('private_token',)):
            raise CredentialMaterialError("Eventbrite stored credential does not match the connector credential fields")
        private_token = material.get("private_token")
        if private_token is not None and not (isinstance(private_token, str)):
            raise CredentialMaterialError("Eventbrite credential private_token has an invalid type")
        if not private_token:
            raise CredentialMaterialError("Eventbrite credential private_token is required")
        return Credentials(SecretString(private_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Eventbrite connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Eventbrite project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Eventbrite project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.eventbrite.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Eventbrite configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Eventbrite configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Eventbrite configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Eventbrite configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
