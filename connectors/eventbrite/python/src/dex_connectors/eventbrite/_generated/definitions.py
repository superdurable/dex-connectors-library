# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "eventbrite"
PROVIDER = "eventbrite"
LIST_ORGANIZATIONS_OPERATION_ID = "listOrganizations"
LIST_EVENTS_OPERATION_ID = "listEvents"
GET_ATTENDEE_OPERATION_ID = "getAttendee"
GET_EVENT_OPERATION_ID = "getEvent"
PUBLISH_EVENT_OPERATION_ID = "publishEvent"
CREATE_EVENT_OPERATION_ID = "createEvent"
COPY_EVENT_OPERATION_ID = "copyEvent"
UPDATE_EVENT_OPERATION_ID = "updateEvent"
UNPUBLISH_EVENT_OPERATION_ID = "unpublishEvent"
CANCEL_EVENT_OPERATION_ID = "cancelEvent"
DELETE_EVENT_OPERATION_ID = "deleteEvent"
LIST_ATTENDEES_BY_EVENT_OPERATION_ID = "listAttendeesByEvent"
LIST_ATTENDEES_BY_ORGANIZATION_OPERATION_ID = "listAttendeesByOrganization"
GET_ORDER_OPERATION_ID = "getOrder"
LIST_ORDERS_BY_EVENT_OPERATION_ID = "listOrdersByEvent"
LIST_ORDERS_BY_ORGANIZATION_OPERATION_ID = "listOrdersByOrganization"
GET_TICKET_CLASS_OPERATION_ID = "getTicketClass"
LIST_TICKET_CLASSES_OPERATION_ID = "listTicketClasses"
UPDATE_TICKET_CLASS_OPERATION_ID = "updateTicketClass"
CREATE_TICKET_CLASS_OPERATION_ID = "createTicketClass"
CANCELED = "canceled"
COPIED = "copied"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
PUBLISHED = "published"
UNCERTAIN = "uncertain"
UNPUBLISHED = "unpublished"
UPDATED = "updated"

LIST_ORGANIZATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ORGANIZATIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Eventbrite returned the organization page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EVENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EVENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Eventbrite returned the event page.", False),
        BranchDefinition(NOT_FOUND, "The organization does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ATTENDEE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ATTENDEE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Eventbrite returned attendee metadata.", False),
        BranchDefinition(NOT_FOUND, "The attendee does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EVENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Eventbrite returned the event.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

PUBLISH_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_EVENT_OPERATION_ID),
    (
        BranchDefinition(PUBLISHED, "The event is published.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively refused publication.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_EVENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Eventbrite created the draft event.", False),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively refused the event.", True),
        BranchDefinition(UNCERTAIN, "An earlier create may have succeeded but no event can be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

COPY_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, COPY_EVENT_OPERATION_ID),
    (
        BranchDefinition(COPIED, "Eventbrite returned the new event.", False),
        BranchDefinition(NOT_FOUND, "The source event does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively refused the copy.", True),
        BranchDefinition(UNCERTAIN, "An earlier copy may have succeeded but no new event can be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_EVENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The event has the requested name.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively refused the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized event JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNPUBLISH_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNPUBLISH_EVENT_OPERATION_ID),
    (
        BranchDefinition(UNPUBLISHED, "The event is no longer live.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively refused unpublication.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized event JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_EVENT_OPERATION_ID),
    (
        BranchDefinition(CANCELED, "The event is canceled.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively refused cancellation.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized event JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_EVENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The event is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively refused deletion.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ATTENDEES_BY_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ATTENDEES_BY_EVENT_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Eventbrite returned the requested page.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ATTENDEES_BY_ORGANIZATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ATTENDEES_BY_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Eventbrite returned the requested page.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ORDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ORDER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Eventbrite returned the requested order.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ORDERS_BY_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ORDERS_BY_EVENT_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Eventbrite returned the requested page.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ORDERS_BY_ORGANIZATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ORDERS_BY_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Eventbrite returned the requested page.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TICKET_CLASS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TICKET_CLASS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Eventbrite returned the ticket class.", False),
        BranchDefinition(NOT_FOUND, "The ticket class does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TICKET_CLASSES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TICKET_CLASSES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Eventbrite returned the requested page.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_TICKET_CLASS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TICKET_CLASS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The ticket class name is confirmed.", False),
        BranchDefinition(NOT_FOUND, "The ticket class does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Eventbrite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_TICKET_CLASS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TICKET_CLASS_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Eventbrite confirmed the ticket class identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Eventbrite conclusively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "Eventbrite may have created a ticket class but its identity is unknown.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
