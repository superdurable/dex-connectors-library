# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_INCIDENT_DEFINITION, CREATE_INCIDENT_NOTE_DEFINITION, GET_INCIDENT_DEFINITION, GET_LOG_ENTRY_DEFINITION, GET_USER_DEFINITION, LIST_INCIDENTS_DEFINITION, LIST_INCIDENT_NOTES_DEFINITION, LIST_LOG_ENTRIES_DEFINITION, UPDATE_INCIDENT_DEFINITION
from ..models import CreateIncidentInput, CreateIncidentNoteInput, GetIncidentInput, GetLogEntryInput, GetUserInput, Incident, IncidentNote, IncidentNotes, IncidentPage, ListIncidentNotesInput, ListIncidentsInput, ListLogEntriesInput, LogEntry, LogEntryPage, UpdateIncidentInput, User

class Connection:

    __slots__ = ('_list_incidents', '_get_incident', '_list_incident_notes', '_list_log_entries', '_get_log_entry', '_get_user', '_update_incident', '_create_incident', '_create_incident_note', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_incidents: Query[ListIncidentsInput, IncidentPage],
        get_incident: Query[GetIncidentInput, Incident],
        list_incident_notes: Query[ListIncidentNotesInput, IncidentNotes],
        list_log_entries: Query[ListLogEntriesInput, LogEntryPage],
        get_log_entry: Query[GetLogEntryInput, LogEntry],
        get_user: Query[GetUserInput, User],
        update_incident: Mutation[UpdateIncidentInput, Incident],
        create_incident: Mutation[CreateIncidentInput, Incident],
        create_incident_note: Mutation[CreateIncidentNoteInput, IncidentNote],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_incidents is None or get_incident is None or list_incident_notes is None or list_log_entries is None or get_log_entry is None or get_user is None or update_incident is None or create_incident is None or create_incident_note is None:
            raise ValueError("PagerDuty connection provider and operations are required")
        if list_incidents.definition().operation != LIST_INCIDENTS_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if get_incident.definition().operation != GET_INCIDENT_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if list_incident_notes.definition().operation != LIST_INCIDENT_NOTES_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if list_log_entries.definition().operation != LIST_LOG_ENTRIES_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if get_log_entry.definition().operation != GET_LOG_ENTRY_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if update_incident.definition().operation != UPDATE_INCIDENT_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if create_incident.definition().operation != CREATE_INCIDENT_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        if create_incident_note.definition().operation != CREATE_INCIDENT_NOTE_DEFINITION.operation:
            raise ValueError("PagerDuty connection operation identity differs")
        self.reference = reference
        self._list_incidents = list_incidents
        self._get_incident = get_incident
        self._list_incident_notes = list_incident_notes
        self._list_log_entries = list_log_entries
        self._get_log_entry = get_log_entry
        self._get_user = get_user
        self._update_incident = update_incident
        self._create_incident = create_incident
        self._create_incident_note = create_incident_note
        self._client = client

    def list_incidents(self) -> Query[ListIncidentsInput, IncidentPage]:
        return self._list_incidents

    def get_incident(self) -> Query[GetIncidentInput, Incident]:
        return self._get_incident

    def list_incident_notes(self) -> Query[ListIncidentNotesInput, IncidentNotes]:
        return self._list_incident_notes

    def list_log_entries(self) -> Query[ListLogEntriesInput, LogEntryPage]:
        return self._list_log_entries

    def get_log_entry(self) -> Query[GetLogEntryInput, LogEntry]:
        return self._get_log_entry

    def get_user(self) -> Query[GetUserInput, User]:
        return self._get_user

    def update_incident(self) -> Mutation[UpdateIncidentInput, Incident]:
        return self._update_incident

    def create_incident(self) -> Mutation[CreateIncidentInput, Incident]:
        return self._create_incident

    def create_incident_note(self) -> Mutation[CreateIncidentNoteInput, IncidentNote]:
        return self._create_incident_note

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "pagerduty.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("PagerDuty connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.pagerduty.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("PagerDuty client is required")
    return Connection(reference, client.list_incidents(), client.get_incident(), client.list_incident_notes(), client.list_log_entries(), client.get_log_entry(), client.get_user(), client.update_incident(), client.create_incident(), client.create_incident_note(), client)

setattr(new_connection, '__module__', 'dex_connectors.pagerduty.connection')


def new_connection_with_operations(
    list_incidents: Query[ListIncidentsInput, IncidentPage],
    get_incident: Query[GetIncidentInput, Incident],
    list_incident_notes: Query[ListIncidentNotesInput, IncidentNotes],
    list_log_entries: Query[ListLogEntriesInput, LogEntryPage],
    get_log_entry: Query[GetLogEntryInput, LogEntry],
    get_user: Query[GetUserInput, User],
    update_incident: Mutation[UpdateIncidentInput, Incident],
    create_incident: Mutation[CreateIncidentInput, Incident],
    create_incident_note: Mutation[CreateIncidentNoteInput, IncidentNote],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_incidents, get_incident, list_incident_notes, list_log_entries, get_log_entry, get_user, update_incident, create_incident, create_incident_note)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.pagerduty.connection')


class CredentialMaterialError(ValueError):
    "Stored PagerDuty credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("PagerDuty stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("PagerDuty stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("PagerDuty credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("PagerDuty credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("PagerDuty connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("PagerDuty project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("PagerDuty project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.pagerduty.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("PagerDuty configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("PagerDuty configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("PagerDuty configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("PagerDuty configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
