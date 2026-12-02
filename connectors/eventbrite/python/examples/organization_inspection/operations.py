# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Eventbrite management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.eventbrite import (
    AttendeesPage,
    CancelEventInput,
    Connection,
    CopyEventInput,
    CreateEventInput,
    CreateTicketClassInput,
    DeletedEvent,
    DeleteEventInput,
    EventMetadata,
    GetEventInput,
    GetOrderInput,
    GetTicketClassInput,
    ListAttendeesByEventInput,
    ListAttendeesByOrganizationInput,
    ListOrdersByEventInput,
    ListOrdersByOrganizationInput,
    ListTicketClassesInput,
    OrderMetadata,
    OrdersPage,
    PublishEventInput,
    TicketClassesPage,
    TicketClassMetadata,
    UnpublishEventInput,
    UpdateEventInput,
    UpdateTicketClassInput,
    new_cancel_event_step,
    new_copy_event_step,
    new_create_event_step,
    new_create_ticket_class_step,
    new_delete_event_step,
    new_get_event_step,
    new_get_order_step,
    new_get_ticket_class_step,
    new_list_attendees_by_event_step,
    new_list_attendees_by_organization_step,
    new_list_orders_by_event_step,
    new_list_orders_by_organization_step,
    new_list_ticket_classes_step,
    new_publish_event_step,
    new_unpublish_event_step,
    new_update_event_step,
    new_update_ticket_class_step,
)

CONNECTION_NAME = "eventbrite"


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the found result."
class _GetEventCompleted(dex.Step[QueryResult[EventMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteGetEventCompleted"

    def execute(self, context: dex.Context, input: QueryResult[EventMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetEventFlow(dex.Flow[GetEventInput]):
    """Read one event's ID, name, and status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetEventCompleted()
        self._operation = new_get_event_step(
            step_type="EventbriteGetEvent",
            step_input_type=GetEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Read one event's ID, name, and status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteGetEventPython"

    def get_steps(self) -> dex.StepList[GetEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the published result."
class _PublishEventCompleted(dex.Step[MutationResult[EventMetadata]]):
    def get_step_type(self) -> str:
        return "EventbritePublishEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EventMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PublishEventFlow(dex.Flow[PublishEventInput]):
    """Publish one draft event and confirm its live status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PublishEventCompleted()
        self._operation = new_publish_event_step(
            step_type="EventbritePublishEvent",
            step_input_type=PublishEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Publish one draft event and confirm its live status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            published=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbritePublishEventPython"

    def get_steps(self) -> dex.StepList[PublishEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the created result."
class _CreateEventCompleted(dex.Step[MutationResult[EventMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteCreateEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EventMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateEventFlow(dex.Flow[CreateEventInput]):
    """Create one draft event in an organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateEventCompleted()
        self._operation = new_create_event_step(
            step_type="EventbriteCreateEvent",
            step_input_type=CreateEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Create one draft event in an organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteCreateEventPython"

    def get_steps(self) -> dex.StepList[CreateEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the copied result."
class _CopyEventCompleted(dex.Step[MutationResult[EventMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteCopyEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EventMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CopyEventFlow(dex.Flow[CopyEventInput]):
    """Copy an event into a new draft event with a new ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CopyEventCompleted()
        self._operation = new_copy_event_step(
            step_type="EventbriteCopyEvent",
            step_input_type=CopyEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Copy an event into a new draft event with a new ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            copied=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteCopyEventPython"

    def get_steps(self) -> dex.StepList[CopyEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the updated result."
class _UpdateEventCompleted(dex.Step[MutationResult[EventMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteUpdateEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EventMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateEventFlow(dex.Flow[UpdateEventInput]):
    """Replace one event's name with the requested text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateEventCompleted()
        self._operation = new_update_event_step(
            step_type="EventbriteUpdateEvent",
            step_input_type=UpdateEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Replace one event's name with the requested text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteUpdateEventPython"

    def get_steps(self) -> dex.StepList[UpdateEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the unpublished result."
class _UnpublishEventCompleted(dex.Step[MutationResult[EventMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteUnpublishEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EventMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnpublishEventFlow(dex.Flow[UnpublishEventInput]):
    """Remove one live event from publication after checking its current status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnpublishEventCompleted()
        self._operation = new_unpublish_event_step(
            step_type="EventbriteUnpublishEvent",
            step_input_type=UnpublishEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Remove one live event from publication after checking its current status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unpublished=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteUnpublishEventPython"

    def get_steps(self) -> dex.StepList[UnpublishEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the canceled result."
class _CancelEventCompleted(dex.Step[MutationResult[EventMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteCancelEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EventMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelEventFlow(dex.Flow[CancelEventInput]):
    """Cancel one event after checking its current status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelEventCompleted()
        self._operation = new_cancel_event_step(
            step_type="EventbriteCancelEvent",
            step_input_type=CancelEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Cancel one event after checking its current status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            canceled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteCancelEventPython"

    def get_steps(self) -> dex.StepList[CancelEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the deleted result."
class _DeleteEventCompleted(dex.Step[MutationResult[DeletedEvent]]):
    def get_step_type(self) -> str:
        return "EventbriteDeleteEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteEventFlow(dex.Flow[DeleteEventInput]):
    """Delete an event, treating an already absent event as deleted."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteEventCompleted()
        self._operation = new_delete_event_step(
            step_type="EventbriteDeleteEvent",
            step_input_type=DeleteEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Delete an event, treating an already absent event as deleted.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteDeleteEventPython"

    def get_steps(self) -> dex.StepList[DeleteEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the listed result."
class _ListAttendeesByEventCompleted(dex.Step[QueryResult[AttendeesPage]]):
    def get_step_type(self) -> str:
        return "EventbriteListAttendeesByEventCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AttendeesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAttendeesByEventFlow(dex.Flow[ListAttendeesByEventInput]):
    """List one page of attendee identities and statuses for an event."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAttendeesByEventCompleted()
        self._operation = new_list_attendees_by_event_step(
            step_type="EventbriteListAttendeesByEvent",
            step_input_type=ListAttendeesByEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "List one page of attendee identities and statuses for an event.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteListAttendeesByEventPython"

    def get_steps(self) -> dex.StepList[ListAttendeesByEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the listed result."
class _ListAttendeesByOrganizationCompleted(dex.Step[QueryResult[AttendeesPage]]):
    def get_step_type(self) -> str:
        return "EventbriteListAttendeesByOrganizationCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AttendeesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAttendeesByOrganizationFlow(dex.Flow[ListAttendeesByOrganizationInput]):
    """List one page of attendee identities and statuses across an organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAttendeesByOrganizationCompleted()
        self._operation = new_list_attendees_by_organization_step(
            step_type="EventbriteListAttendeesByOrganization",
            step_input_type=ListAttendeesByOrganizationInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "List one page of attendee identities and statuses across an organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteListAttendeesByOrganizationPython"

    def get_steps(self) -> dex.StepList[ListAttendeesByOrganizationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the found result."
class _GetOrderCompleted(dex.Step[QueryResult[OrderMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteGetOrderCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrderMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrderFlow(dex.Flow[GetOrderInput]):
    """Read one order's identity, status, and creation time."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrderCompleted()
        self._operation = new_get_order_step(
            step_type="EventbriteGetOrder",
            step_input_type=GetOrderInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Read one order's identity, status, and creation time.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteGetOrderPython"

    def get_steps(self) -> dex.StepList[GetOrderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the listed result."
class _ListOrdersByEventCompleted(dex.Step[QueryResult[OrdersPage]]):
    def get_step_type(self) -> str:
        return "EventbriteListOrdersByEventCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrdersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrdersByEventFlow(dex.Flow[ListOrdersByEventInput]):
    """List one page of order identities and statuses for an event."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrdersByEventCompleted()
        self._operation = new_list_orders_by_event_step(
            step_type="EventbriteListOrdersByEvent",
            step_input_type=ListOrdersByEventInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "List one page of order identities and statuses for an event.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteListOrdersByEventPython"

    def get_steps(self) -> dex.StepList[ListOrdersByEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the listed result."
class _ListOrdersByOrganizationCompleted(dex.Step[QueryResult[OrdersPage]]):
    def get_step_type(self) -> str:
        return "EventbriteListOrdersByOrganizationCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrdersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrdersByOrganizationFlow(dex.Flow[ListOrdersByOrganizationInput]):
    """List one page of order identities and statuses across an organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrdersByOrganizationCompleted()
        self._operation = new_list_orders_by_organization_step(
            step_type="EventbriteListOrdersByOrganization",
            step_input_type=ListOrdersByOrganizationInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "List one page of order identities and statuses across an organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteListOrdersByOrganizationPython"

    def get_steps(self) -> dex.StepList[ListOrdersByOrganizationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the found result."
class _GetTicketClassCompleted(dex.Step[QueryResult[TicketClassMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteGetTicketClassCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TicketClassMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTicketClassFlow(dex.Flow[GetTicketClassInput]):
    """Retrieve one ticket class identity, name, and quantity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTicketClassCompleted()
        self._operation = new_get_ticket_class_step(
            step_type="EventbriteGetTicketClass",
            step_input_type=GetTicketClassInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Retrieve one ticket class identity, name, and quantity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteGetTicketClassPython"

    def get_steps(self) -> dex.StepList[GetTicketClassInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the listed result."
class _ListTicketClassesCompleted(dex.Step[QueryResult[TicketClassesPage]]):
    def get_step_type(self) -> str:
        return "EventbriteListTicketClassesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TicketClassesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTicketClassesFlow(dex.Flow[ListTicketClassesInput]):
    """List one event's ticket classes with pagination."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTicketClassesCompleted()
        self._operation = new_list_ticket_classes_step(
            step_type="EventbriteListTicketClasses",
            step_input_type=ListTicketClassesInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "List one event's ticket classes with pagination.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteListTicketClassesPython"

    def get_steps(self) -> dex.StepList[ListTicketClassesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the updated result."
class _UpdateTicketClassCompleted(dex.Step[MutationResult[TicketClassMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteUpdateTicketClassCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TicketClassMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTicketClassFlow(dex.Flow[UpdateTicketClassInput]):
    """Replace one ticket class name and verify the change."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTicketClassCompleted()
        self._operation = new_update_ticket_class_step(
            step_type="EventbriteUpdateTicketClass",
            step_input_type=UpdateTicketClassInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Replace one ticket class name and verify the change.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteUpdateTicketClassPython"

    def get_steps(self) -> dex.StepList[UpdateTicketClassInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:eventbrite group-label:"Eventbrite"
# dex:explanation text:"Return the created result."
class _CreateTicketClassCompleted(dex.Step[MutationResult[TicketClassMetadata]]):
    def get_step_type(self) -> str:
        return "EventbriteCreateTicketClassCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TicketClassMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTicketClassFlow(dex.Flow[CreateTicketClassInput]):
    """Create one free ticket class for an event."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTicketClassCompleted()
        self._operation = new_create_ticket_class_step(
            step_type="EventbriteCreateTicketClass",
            step_input_type=CreateTicketClassInput,
            annotations={
                "groupId": "eventbrite",
                "groupLabel": "Eventbrite",
                "explanation": "Create one free ticket class for an event.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "EventbriteCreateTicketClassPython"

    def get_steps(self) -> dex.StepList[CreateTicketClassInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
