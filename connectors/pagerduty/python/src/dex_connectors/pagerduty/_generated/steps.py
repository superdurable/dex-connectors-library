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
from ..models import CreateIncidentInput, CreateIncidentNoteInput, GetIncidentInput, GetLogEntryInput, GetUserInput, Incident, IncidentNote, IncidentNotes, IncidentPage, ListIncidentNotesInput, ListIncidentsInput, ListLogEntriesInput, LogEntry, LogEntryPage, UpdateIncidentInput, User

StepInput = TypeVar("StepInput")

def new_list_incidents_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListIncidentsInput],
    listed: dex.StepTarget[QueryResult[IncidentPage]],
    provider_rejected: dex.StepTarget[QueryResult[IncidentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[IncidentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[IncidentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[IncidentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListIncidentsInput, IncidentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_incidents"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_incidents_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_get_incident_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetIncidentInput],
    found: dex.StepTarget[QueryResult[Incident]],
    not_found: dex.StepTarget[QueryResult[Incident]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Incident]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Incident]] | None = None,
    defect: dex.StepTarget[QueryResult[Incident]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Incident]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetIncidentInput, Incident]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_incident"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_incident_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_list_incident_notes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListIncidentNotesInput],
    listed: dex.StepTarget[QueryResult[IncidentNotes]],
    not_found: dex.StepTarget[QueryResult[IncidentNotes]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[IncidentNotes]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[IncidentNotes]] | None = None,
    defect: dex.StepTarget[QueryResult[IncidentNotes]] | None = None,
    result_attribute: dex.Attribute[QueryResult[IncidentNotes]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListIncidentNotesInput, IncidentNotes]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_incident_notes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_incident_notes_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_list_log_entries_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListLogEntriesInput],
    listed: dex.StepTarget[QueryResult[LogEntryPage]],
    provider_rejected: dex.StepTarget[QueryResult[LogEntryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LogEntryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[LogEntryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LogEntryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListLogEntriesInput, LogEntryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_log_entries"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_log_entries_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_get_log_entry_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetLogEntryInput],
    found: dex.StepTarget[QueryResult[LogEntry]],
    not_found: dex.StepTarget[QueryResult[LogEntry]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[LogEntry]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LogEntry]] | None = None,
    defect: dex.StepTarget[QueryResult[LogEntry]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LogEntry]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetLogEntryInput, LogEntry]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_log_entry"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_log_entry_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_get_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserInput],
    found: dex.StepTarget[QueryResult[User]],
    not_found: dex.StepTarget[QueryResult[User]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[User]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[User]] | None = None,
    defect: dex.StepTarget[QueryResult[User]] | None = None,
    result_attribute: dex.Attribute[QueryResult[User]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserInput, User]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_update_incident_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateIncidentInput],
    updated: dex.StepTarget[MutationResult[Incident]],
    not_found: dex.StepTarget[MutationResult[Incident]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Incident]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Incident]] | None = None,
    defect: dex.StepTarget[MutationResult[Incident]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Incident]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateIncidentInput, Incident]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_incident"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_incident_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_create_incident_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateIncidentInput],
    created: dex.StepTarget[MutationResult[Incident]],
    provider_rejected: dex.StepTarget[MutationResult[Incident]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Incident]] | None = None,
    defect: dex.StepTarget[MutationResult[Incident]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Incident]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateIncidentInput, Incident]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_incident"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_incident_step, '__module__', 'dex_connectors.pagerduty.steps')

def new_create_incident_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateIncidentNoteInput],
    created: dex.StepTarget[MutationResult[IncidentNote]],
    not_found: dex.StepTarget[MutationResult[IncidentNote]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[IncidentNote]] | None = None,
    uncertain: dex.StepTarget[MutationResult[IncidentNote]] | None = None,
    defect: dex.StepTarget[MutationResult[IncidentNote]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IncidentNote]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateIncidentNoteInput, IncidentNote]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PagerDuty Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PagerDuty Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PagerDuty Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_incident_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_incident_note_step, '__module__', 'dex_connectors.pagerduty.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
