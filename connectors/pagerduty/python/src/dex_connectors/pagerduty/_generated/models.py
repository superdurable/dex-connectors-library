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


# ListIncidentsInput chooses one incident page.
@dataclass(frozen=True, slots=True)
class ListIncidentsInput:
    # Limit is the maximum number of incidents requested, from 1 through 100; zero selects 25.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page offset; zero starts at the first incident.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListIncidentsInput, '__module__', 'dex_connectors.pagerduty.models')


# Incident contains selected incident fields.
@dataclass(frozen=True, slots=True)
class Incident:
    # ID is the provider's stable resource identifier.
    id: str = ''
    # Title is the provider's display title.
    title: str = ''
    # Status is the provider's current status.
    status: str = ''


setattr(Incident, '__module__', 'dex_connectors.pagerduty.models')


# IncidentPage is one page of incidents.
@dataclass(frozen=True, slots=True)
class IncidentPage:
    # Incidents contains one incident page.
    incidents: tuple[Incident, ...] = ()
    # Limit is the maximum number of incidents requested.
    limit: int = 0
    # Offset is the zero-based page offset.
    offset: int = 0
    # More reports whether another incident page exists.
    more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'incidents', _replace_nil_slices(self.incidents, 1))


IncidentPage.__annotations__['incidents'] = tuple[Incident, ...] | None
IncidentPage.__dataclass_fields__['incidents'].type = tuple[Incident, ...] | None
setattr(IncidentPage, '__module__', 'dex_connectors.pagerduty.models')


# GetIncidentInput identifies an incident.
@dataclass(frozen=True, slots=True)
class GetIncidentInput:
    # ID is the provider's stable resource identifier.
    id: str = ''


setattr(GetIncidentInput, '__module__', 'dex_connectors.pagerduty.models')


# ListIncidentNotesInput identifies the incident whose notes are requested.
@dataclass(frozen=True, slots=True)
class ListIncidentNotesInput:
    # IncidentID is the PagerDuty incident identifier.
    incident_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'incidentId'})


setattr(ListIncidentNotesInput, '__module__', 'dex_connectors.pagerduty.models')


# IncidentNote is a note recorded on an incident.
@dataclass(frozen=True, slots=True)
class IncidentNote:
    # ID is the PagerDuty note identifier.
    id: str = ''
    # Content is the note text.
    content: str = ''
    # CreatedAt is the provider timestamp.
    created_at: str = ''


setattr(IncidentNote, '__module__', 'dex_connectors.pagerduty.models')


# IncidentNotes contains notes on one incident.
@dataclass(frozen=True, slots=True)
class IncidentNotes:
    # Notes is the ordered set returned by PagerDuty.
    notes: tuple[IncidentNote, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


IncidentNotes.__annotations__['notes'] = tuple[IncidentNote, ...] | None
IncidentNotes.__dataclass_fields__['notes'].type = tuple[IncidentNote, ...] | None
setattr(IncidentNotes, '__module__', 'dex_connectors.pagerduty.models')


# ListLogEntriesInput chooses one account log page.
@dataclass(frozen=True, slots=True)
class ListLogEntriesInput:
    # Limit is the page size from 1 through 100; zero selects 25.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListLogEntriesInput, '__module__', 'dex_connectors.pagerduty.models')


# LogEntry contains selected incident audit fields.
@dataclass(frozen=True, slots=True)
class LogEntry:
    # ID is the log entry identifier.
    id: str = ''
    # Type identifies the event category.
    type: str = ''
    # Summary describes the event.
    summary: str = ''


setattr(LogEntry, '__module__', 'dex_connectors.pagerduty.models')


# LogEntryPage is one page of account log entries.
@dataclass(frozen=True, slots=True)
class LogEntryPage:
    # LogEntries contains the returned entries.
    log_entries: tuple[LogEntry, ...] = ()
    # Limit is the page size.
    limit: int = 0
    # Offset is the zero-based page offset.
    offset: int = 0
    # More reports whether another page exists.
    more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'log_entries', _replace_nil_slices(self.log_entries, 1))


LogEntryPage.__annotations__['log_entries'] = tuple[LogEntry, ...] | None
LogEntryPage.__dataclass_fields__['log_entries'].type = tuple[LogEntry, ...] | None
setattr(LogEntryPage, '__module__', 'dex_connectors.pagerduty.models')


# GetLogEntryInput identifies a PagerDuty log entry.
@dataclass(frozen=True, slots=True)
class GetLogEntryInput:
    # ID is the log entry identifier.
    id: str = ''


setattr(GetLogEntryInput, '__module__', 'dex_connectors.pagerduty.models')


# GetUserInput identifies a PagerDuty user.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # ID is the user identifier.
    id: str = ''


setattr(GetUserInput, '__module__', 'dex_connectors.pagerduty.models')


# User contains selected PagerDuty profile fields.
@dataclass(frozen=True, slots=True)
class User:
    # ID is the user identifier.
    id: str = ''
    # Name is the display name.
    name: str = ''
    # Email is the account email address.
    email: str = ''


setattr(User, '__module__', 'dex_connectors.pagerduty.models')


# UpdateIncidentInput sets one incident to a terminal or acknowledged state.
@dataclass(frozen=True, slots=True)
class UpdateIncidentInput:
    # ID is the PagerDuty incident identifier.
    id: str = ''
    # Status is acknowledged or resolved.
    status: str = ''
    # FromUserEmail is an existing PagerDuty user's email address for the From header.
    from_user_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromUserEmail'})


setattr(UpdateIncidentInput, '__module__', 'dex_connectors.pagerduty.models')


# CreateIncidentInput creates an incident on one service.
@dataclass(frozen=True, slots=True)
class CreateIncidentInput:
    # ServiceID identifies the PagerDuty service.
    service_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'serviceId'})
    # Title is the incident summary.
    title: str = ''
    # FromUserEmail is an existing PagerDuty user's email address for the From header.
    from_user_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromUserEmail'})


setattr(CreateIncidentInput, '__module__', 'dex_connectors.pagerduty.models')


# CreateIncidentNoteInput adds text to one incident.
@dataclass(frozen=True, slots=True)
class CreateIncidentNoteInput:
    # IncidentID identifies the target incident.
    incident_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'incidentId'})
    # Content is the note text.
    content: str = ''
    # FromUserEmail is an existing PagerDuty user's email address for the From header.
    from_user_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromUserEmail'})


setattr(CreateIncidentNoteInput, '__module__', 'dex_connectors.pagerduty.models')
