# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AttendeeMetadata, AttendeesPage, CancelEventInput, CopyEventInput, CreateEventInput, CreateTicketClassInput, DeleteEventInput, DeletedEvent, EventMetadata, EventsPage, GetAttendeeInput, GetEventInput, GetOrderInput, GetTicketClassInput, ListAttendeesByEventInput, ListAttendeesByOrganizationInput, ListEventsInput, ListOrdersByEventInput, ListOrdersByOrganizationInput, ListOrganizationsInput, ListTicketClassesInput, OrderMetadata, OrdersPage, OrganizationsPage, PublishEventInput, TicketClassMetadata, TicketClassesPage, UnpublishEventInput, UpdateEventInput, UpdateTicketClassInput

StepInput = TypeVar("StepInput")

def new_list_organizations_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListOrganizationsInput],
    listed: dex.StepTarget[QueryResult[OrganizationsPage]],
    provider_rejected: dex.StepTarget[QueryResult[OrganizationsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[OrganizationsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[OrganizationsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[OrganizationsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListOrganizationsInput, OrganizationsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_organizations"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_organizations_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_list_events_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEventsInput],
    listed: dex.StepTarget[QueryResult[EventsPage]],
    not_found: dex.StepTarget[QueryResult[EventsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EventsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EventsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EventsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EventsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEventsInput, EventsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_events"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_events_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_get_attendee_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAttendeeInput],
    found: dex.StepTarget[QueryResult[AttendeeMetadata]],
    not_found: dex.StepTarget[QueryResult[AttendeeMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AttendeeMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AttendeeMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[AttendeeMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AttendeeMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAttendeeInput, AttendeeMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_attendee"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_attendee_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_get_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEventInput],
    found: dex.StepTarget[QueryResult[EventMetadata]],
    not_found: dex.StepTarget[QueryResult[EventMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EventMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EventMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[EventMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EventMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEventInput, EventMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_publish_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PublishEventInput],
    published: dex.StepTarget[MutationResult[EventMetadata]],
    not_found: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PublishEventInput, EventMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "published": published,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "publish_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_publish_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_create_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateEventInput],
    created: dex.StepTarget[MutationResult[EventMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateEventInput, EventMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_copy_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CopyEventInput],
    copied: dex.StepTarget[MutationResult[EventMetadata]],
    not_found: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CopyEventInput, EventMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "copied": copied,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "copy_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_copy_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_update_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateEventInput],
    updated: dex.StepTarget[MutationResult[EventMetadata]],
    not_found: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateEventInput, EventMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_unpublish_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UnpublishEventInput],
    unpublished: dex.StepTarget[MutationResult[EventMetadata]],
    not_found: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UnpublishEventInput, EventMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unpublished": unpublished,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "unpublish_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unpublish_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_cancel_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelEventInput],
    canceled: dex.StepTarget[MutationResult[EventMetadata]],
    not_found: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EventMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CancelEventInput, EventMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "canceled": canceled,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "cancel_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_delete_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteEventInput],
    deleted: dex.StepTarget[MutationResult[DeletedEvent]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedEvent]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedEvent]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedEvent]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteEventInput, DeletedEvent]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_list_attendees_by_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAttendeesByEventInput],
    listed: dex.StepTarget[QueryResult[AttendeesPage]],
    not_found: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AttendeesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAttendeesByEventInput, AttendeesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_attendees_by_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_attendees_by_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_list_attendees_by_organization_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAttendeesByOrganizationInput],
    listed: dex.StepTarget[QueryResult[AttendeesPage]],
    not_found: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AttendeesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AttendeesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAttendeesByOrganizationInput, AttendeesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_attendees_by_organization"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_attendees_by_organization_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_get_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetOrderInput],
    found: dex.StepTarget[QueryResult[OrderMetadata]],
    not_found: dex.StepTarget[QueryResult[OrderMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[OrderMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[OrderMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[OrderMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[OrderMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetOrderInput, OrderMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_order_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_list_orders_by_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListOrdersByEventInput],
    listed: dex.StepTarget[QueryResult[OrdersPage]],
    not_found: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[OrdersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListOrdersByEventInput, OrdersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_orders_by_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_orders_by_event_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_list_orders_by_organization_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListOrdersByOrganizationInput],
    listed: dex.StepTarget[QueryResult[OrdersPage]],
    not_found: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[OrdersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListOrdersByOrganizationInput, OrdersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_orders_by_organization"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_orders_by_organization_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_get_ticket_class_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTicketClassInput],
    found: dex.StepTarget[QueryResult[TicketClassMetadata]],
    not_found: dex.StepTarget[QueryResult[TicketClassMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TicketClassMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TicketClassMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[TicketClassMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TicketClassMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTicketClassInput, TicketClassMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_ticket_class"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ticket_class_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_list_ticket_classes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTicketClassesInput],
    listed: dex.StepTarget[QueryResult[TicketClassesPage]],
    not_found: dex.StepTarget[QueryResult[TicketClassesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TicketClassesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TicketClassesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TicketClassesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TicketClassesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTicketClassesInput, TicketClassesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_ticket_classes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ticket_classes_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_update_ticket_class_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTicketClassInput],
    updated: dex.StepTarget[MutationResult[TicketClassMetadata]],
    not_found: dex.StepTarget[MutationResult[TicketClassMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TicketClassMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TicketClassMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[TicketClassMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TicketClassMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTicketClassInput, TicketClassMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_ticket_class"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_ticket_class_step, '__module__', 'dex_connectors.eventbrite.steps')

def new_create_ticket_class_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTicketClassInput],
    created: dex.StepTarget[MutationResult[TicketClassMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[TicketClassMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[TicketClassMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[TicketClassMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TicketClassMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTicketClassInput, TicketClassMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Eventbrite Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Eventbrite Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Eventbrite Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_ticket_class"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_ticket_class_step, '__module__', 'dex_connectors.eventbrite.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
