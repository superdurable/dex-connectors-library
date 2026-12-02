# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateIncidentInput, CreateIncidentNoteInput, GetIncidentInput, GetLogEntryInput, GetUserInput, Incident, IncidentNote, IncidentNotes, IncidentPage, ListIncidentNotesInput, ListIncidentsInput, ListLogEntriesInput, LogEntry, LogEntryPage, UpdateIncidentInput, User
from .definitions import CONNECTOR_ID, CREATED, CREATE_INCIDENT_DEFINITION, CREATE_INCIDENT_NOTE_DEFINITION, DEFECT, FOUND, GET_INCIDENT_DEFINITION, GET_LOG_ENTRY_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_INCIDENTS_DEFINITION, LIST_INCIDENT_NOTES_DEFINITION, LIST_LOG_ENTRIES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_INCIDENT_DEFINITION

def list_incidents_listed(value: IncidentPage, failure: Failure | None = None) -> Case[IncidentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_incidents_listed, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incidents_provider_rejected(value: IncidentPage, failure: Failure | None = None) -> Case[IncidentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_incidents_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incidents_invalid_response(value: IncidentPage, failure: Failure | None = None) -> Case[IncidentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_incidents_invalid_response, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incidents_defect(value: IncidentPage, failure: Failure | None = None) -> Case[IncidentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_incidents_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incidents_retry(failure: Failure, after_seconds: float = 0) -> Case[IncidentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_incidents_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incidents_default() -> Case[IncidentPage]:
    return Case.branch_result(LISTED, IncidentPage(incidents=(Incident(id='P123456', title='API latency', status='triggered'),), limit=25, offset=0, more=False))

setattr(list_incidents_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_incident_found(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_incident_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_incident_not_found(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_incident_not_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_incident_provider_rejected(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_incident_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_incident_invalid_response(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_incident_invalid_response, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_incident_defect(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_incident_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_incident_retry(failure: Failure, after_seconds: float = 0) -> Case[Incident]:
    return Case.retry(failure, after_seconds)

setattr(get_incident_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_incident_default() -> Case[Incident]:
    return Case.branch_result(FOUND, Incident(id='P123456', title='API latency', status='triggered'))

setattr(get_incident_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incident_notes_listed(value: IncidentNotes, failure: Failure | None = None) -> Case[IncidentNotes]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_incident_notes_listed, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incident_notes_not_found(value: IncidentNotes, failure: Failure | None = None) -> Case[IncidentNotes]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_incident_notes_not_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incident_notes_provider_rejected(value: IncidentNotes, failure: Failure | None = None) -> Case[IncidentNotes]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_incident_notes_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incident_notes_invalid_response(value: IncidentNotes, failure: Failure | None = None) -> Case[IncidentNotes]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_incident_notes_invalid_response, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incident_notes_defect(value: IncidentNotes, failure: Failure | None = None) -> Case[IncidentNotes]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_incident_notes_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incident_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[IncidentNotes]:
    return Case.retry(failure, after_seconds)

setattr(list_incident_notes_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_incident_notes_default() -> Case[IncidentNotes]:
    return Case.branch_result(LISTED, IncidentNotes(notes=(IncidentNote(id='PWL7QXS', content='Investigating the alert.', created_at='2026-01-01T00:00:00Z'),)))

setattr(list_incident_notes_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_log_entries_listed(value: LogEntryPage, failure: Failure | None = None) -> Case[LogEntryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_log_entries_listed, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_log_entries_provider_rejected(value: LogEntryPage, failure: Failure | None = None) -> Case[LogEntryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_log_entries_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_log_entries_invalid_response(value: LogEntryPage, failure: Failure | None = None) -> Case[LogEntryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_log_entries_invalid_response, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_log_entries_defect(value: LogEntryPage, failure: Failure | None = None) -> Case[LogEntryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_log_entries_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_log_entries_retry(failure: Failure, after_seconds: float = 0) -> Case[LogEntryPage]:
    return Case.retry(failure, after_seconds)

setattr(list_log_entries_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def list_log_entries_default() -> Case[LogEntryPage]:
    return Case.branch_result(LISTED, LogEntryPage(log_entries=(LogEntry(id='Q02JTSNZWHSEKV', type='trigger_log_entry', summary='Triggered through the API'),), limit=25, offset=0, more=False))

setattr(list_log_entries_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_log_entry_found(value: LogEntry, failure: Failure | None = None) -> Case[LogEntry]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_log_entry_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_log_entry_not_found(value: LogEntry, failure: Failure | None = None) -> Case[LogEntry]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_log_entry_not_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_log_entry_provider_rejected(value: LogEntry, failure: Failure | None = None) -> Case[LogEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_log_entry_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_log_entry_invalid_response(value: LogEntry, failure: Failure | None = None) -> Case[LogEntry]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_log_entry_invalid_response, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_log_entry_defect(value: LogEntry, failure: Failure | None = None) -> Case[LogEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_log_entry_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_log_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[LogEntry]:
    return Case.retry(failure, after_seconds)

setattr(get_log_entry_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_log_entry_default() -> Case[LogEntry]:
    return Case.branch_result(FOUND, LogEntry(id='Q02JTSNZWHSEKV', type='trigger_log_entry', summary='Triggered through the API'))

setattr(get_log_entry_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_user_found(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_user_not_found(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_user_provider_rejected(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_user_invalid_response(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_user_defect(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[User]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def get_user_default() -> Case[User]:
    return Case.branch_result(FOUND, User(id='PXPGF42', name='Example Responder', email='responder@example.com'))

setattr(get_user_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def update_incident_updated(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_incident_updated, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def update_incident_not_found(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_incident_not_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def update_incident_provider_rejected(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_incident_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def update_incident_invalid_response(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_incident_invalid_response, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def update_incident_defect(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_incident_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def update_incident_retry(failure: Failure, after_seconds: float = 0) -> Case[Incident]:
    return Case.retry(failure, after_seconds)

setattr(update_incident_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def update_incident_default() -> Case[Incident]:
    return Case.branch_result(UPDATED, Incident(id='P123456', title='API latency', status='acknowledged'))

setattr(update_incident_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_created(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_incident_created, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_provider_rejected(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_incident_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_uncertain(value: Incident, failure: Failure) -> Case[Incident]:
    return Case.uncertain(value, failure)

setattr(create_incident_uncertain, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_defect(value: Incident, failure: Failure | None = None) -> Case[Incident]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_incident_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_retry(failure: Failure, after_seconds: float = 0) -> Case[Incident]:
    return Case.retry(failure, after_seconds)

setattr(create_incident_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_default() -> Case[Incident]:
    return Case.branch_result(CREATED, Incident(id='P123456', title='API latency', status='triggered'))

setattr(create_incident_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_note_created(value: IncidentNote, failure: Failure | None = None) -> Case[IncidentNote]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_incident_note_created, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_note_not_found(value: IncidentNote, failure: Failure | None = None) -> Case[IncidentNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_incident_note_not_found, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_note_provider_rejected(value: IncidentNote, failure: Failure | None = None) -> Case[IncidentNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_incident_note_provider_rejected, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_note_uncertain(value: IncidentNote, failure: Failure) -> Case[IncidentNote]:
    return Case.uncertain(value, failure)

setattr(create_incident_note_uncertain, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_note_defect(value: IncidentNote, failure: Failure | None = None) -> Case[IncidentNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_incident_note_defect, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_note_retry(failure: Failure, after_seconds: float = 0) -> Case[IncidentNote]:
    return Case.retry(failure, after_seconds)

setattr(create_incident_note_retry, '__module__', "dex_connectors.pagerduty.pagerdutymock")

def create_incident_note_default() -> Case[IncidentNote]:
    return Case.branch_result(CREATED, IncidentNote(id='PWL7QXS', content='Investigating the alert.', created_at='2026-01-01T00:00:00Z'))

setattr(create_incident_note_default, '__module__', "dex_connectors.pagerduty.pagerdutymock")


class Mock:

    def __init__(self, connection_name: str = "pagerduty") -> None:
        self.list_incidents_script: Query[ListIncidentsInput, IncidentPage] = Query(LIST_INCIDENTS_DEFINITION)
        self.list_incidents_script.default(list_incidents_default())
        self.get_incident_script: Query[GetIncidentInput, Incident] = Query(GET_INCIDENT_DEFINITION)
        self.get_incident_script.default(get_incident_default())
        self.list_incident_notes_script: Query[ListIncidentNotesInput, IncidentNotes] = Query(LIST_INCIDENT_NOTES_DEFINITION)
        self.list_incident_notes_script.default(list_incident_notes_default())
        self.list_log_entries_script: Query[ListLogEntriesInput, LogEntryPage] = Query(LIST_LOG_ENTRIES_DEFINITION)
        self.list_log_entries_script.default(list_log_entries_default())
        self.get_log_entry_script: Query[GetLogEntryInput, LogEntry] = Query(GET_LOG_ENTRY_DEFINITION)
        self.get_log_entry_script.default(get_log_entry_default())
        self.get_user_script: Query[GetUserInput, User] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_default())
        self.update_incident_script: Mutation[UpdateIncidentInput, Incident] = Mutation(UPDATE_INCIDENT_DEFINITION)
        self.update_incident_script.default(update_incident_default())
        self.create_incident_script: Mutation[CreateIncidentInput, Incident] = Mutation(CREATE_INCIDENT_DEFINITION)
        self.create_incident_script.default(create_incident_default())
        self.create_incident_note_script: Mutation[CreateIncidentNoteInput, IncidentNote] = Mutation(CREATE_INCIDENT_NOTE_DEFINITION)
        self.create_incident_note_script.default(create_incident_note_default())
        self._connection = new_connection_with_operations(
            list_incidents=self.list_incidents_script,
            get_incident=self.get_incident_script,
            list_incident_notes=self.list_incident_notes_script,
            list_log_entries=self.list_log_entries_script,
            get_log_entry=self.get_log_entry_script,
            get_user=self.get_user_script,
            update_incident=self.update_incident_script,
            create_incident=self.create_incident_script,
            create_incident_note=self.create_incident_note_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.pagerduty.pagerdutymock")

__all__ = [
    "Mock",
    "list_incidents_listed",
    "list_incidents_provider_rejected",
    "list_incidents_invalid_response",
    "list_incidents_defect",
    "list_incidents_retry",
    "list_incidents_default",
    "get_incident_found",
    "get_incident_not_found",
    "get_incident_provider_rejected",
    "get_incident_invalid_response",
    "get_incident_defect",
    "get_incident_retry",
    "get_incident_default",
    "list_incident_notes_listed",
    "list_incident_notes_not_found",
    "list_incident_notes_provider_rejected",
    "list_incident_notes_invalid_response",
    "list_incident_notes_defect",
    "list_incident_notes_retry",
    "list_incident_notes_default",
    "list_log_entries_listed",
    "list_log_entries_provider_rejected",
    "list_log_entries_invalid_response",
    "list_log_entries_defect",
    "list_log_entries_retry",
    "list_log_entries_default",
    "get_log_entry_found",
    "get_log_entry_not_found",
    "get_log_entry_provider_rejected",
    "get_log_entry_invalid_response",
    "get_log_entry_defect",
    "get_log_entry_retry",
    "get_log_entry_default",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_default",
    "update_incident_updated",
    "update_incident_not_found",
    "update_incident_provider_rejected",
    "update_incident_invalid_response",
    "update_incident_defect",
    "update_incident_retry",
    "update_incident_default",
    "create_incident_created",
    "create_incident_provider_rejected",
    "create_incident_uncertain",
    "create_incident_defect",
    "create_incident_retry",
    "create_incident_default",
    "create_incident_note_created",
    "create_incident_note_not_found",
    "create_incident_note_provider_rejected",
    "create_incident_note_uncertain",
    "create_incident_note_defect",
    "create_incident_note_retry",
    "create_incident_note_default",
]
