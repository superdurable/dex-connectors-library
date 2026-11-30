# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, EXPORT_EVENTS_DEFINITION, LIST_SAVED_COHORTS_DEFINITION, QUERY_PROFILES_DEFINITION, TRACK_EVENT_DEFINITION
from ..models import EventImportResult, ExportEventsInput, ExportedEvents, ListSavedCohortsInput, QueriedProfiles, QueryProfilesInput, SavedCohorts, TrackEventInput

class Connection:

    __slots__ = ('_track_event', '_export_events', '_query_profiles', '_list_saved_cohorts', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        track_event: Mutation[TrackEventInput, EventImportResult],
        export_events: Query[ExportEventsInput, ExportedEvents],
        query_profiles: Query[QueryProfilesInput, QueriedProfiles],
        list_saved_cohorts: Query[ListSavedCohortsInput, SavedCohorts],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or track_event is None or export_events is None or query_profiles is None or list_saved_cohorts is None:
            raise ValueError("Mixpanel connection provider and operations are required")
        if track_event.definition().operation != TRACK_EVENT_DEFINITION.operation:
            raise ValueError("Mixpanel connection operation identity differs")
        if export_events.definition().operation != EXPORT_EVENTS_DEFINITION.operation:
            raise ValueError("Mixpanel connection operation identity differs")
        if query_profiles.definition().operation != QUERY_PROFILES_DEFINITION.operation:
            raise ValueError("Mixpanel connection operation identity differs")
        if list_saved_cohorts.definition().operation != LIST_SAVED_COHORTS_DEFINITION.operation:
            raise ValueError("Mixpanel connection operation identity differs")
        self.reference = reference
        self._track_event = track_event
        self._export_events = export_events
        self._query_profiles = query_profiles
        self._list_saved_cohorts = list_saved_cohorts
        self._client = client

    def track_event(self) -> Mutation[TrackEventInput, EventImportResult]:
        return self._track_event

    def export_events(self) -> Query[ExportEventsInput, ExportedEvents]:
        return self._export_events

    def query_profiles(self) -> Query[QueryProfilesInput, QueriedProfiles]:
        return self._query_profiles

    def list_saved_cohorts(self) -> Query[ListSavedCohortsInput, SavedCohorts]:
        return self._list_saved_cohorts

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "mixpanel.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Mixpanel connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.mixpanel.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Mixpanel client is required")
    return Connection(reference, client.track_event(), client.export_events(), client.query_profiles(), client.list_saved_cohorts(), client)

setattr(new_connection, '__module__', 'dex_connectors.mixpanel.connection')


def new_connection_with_operations(
    track_event: Mutation[TrackEventInput, EventImportResult],
    export_events: Query[ExportEventsInput, ExportedEvents],
    query_profiles: Query[QueryProfilesInput, QueriedProfiles],
    list_saved_cohorts: Query[ListSavedCohortsInput, SavedCohorts],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, track_event, export_events, query_profiles, list_saved_cohorts)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.mixpanel.connection')


class CredentialMaterialError(ValueError):
    "Stored Mixpanel credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Mixpanel stored credential does not match the connector credential fields")
        if set(material) - set(('service_account_username', 'service_account_secret')):
            raise CredentialMaterialError("Mixpanel stored credential does not match the connector credential fields")
        service_account_username = material.get("service_account_username")
        if service_account_username is not None and not (isinstance(service_account_username, str)):
            raise CredentialMaterialError("Mixpanel credential service_account_username has an invalid type")
        service_account_secret = material.get("service_account_secret")
        if service_account_secret is not None and not (isinstance(service_account_secret, str)):
            raise CredentialMaterialError("Mixpanel credential service_account_secret has an invalid type")
        if not service_account_username:
            raise CredentialMaterialError("Mixpanel credential service_account_username is required")
        if not service_account_secret:
            raise CredentialMaterialError("Mixpanel credential service_account_secret is required")
        return Credentials(SecretString(service_account_username), SecretString(service_account_secret))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Mixpanel connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Mixpanel project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Mixpanel project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.mixpanel.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "exportBaseUrl", "queryBaseUrl", "projectId", "timeout", "maxResponseBytes"}:
        raise ValueError("Mixpanel configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Mixpanel configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "exportBaseUrl" in value:
        export_base_url = value["exportBaseUrl"]
        if not (isinstance(export_base_url, str)):
            raise ValueError("Mixpanel configuration exportBaseUrl has an invalid type")
        config_arguments['export_base_url'] = export_base_url
    if "queryBaseUrl" in value:
        query_base_url = value["queryBaseUrl"]
        if not (isinstance(query_base_url, str)):
            raise ValueError("Mixpanel configuration queryBaseUrl has an invalid type")
        config_arguments['query_base_url'] = query_base_url
    if "projectId" in value:
        project_id = value["projectId"]
        if not (type(project_id) is int):
            raise ValueError("Mixpanel configuration projectId has an invalid type")
        config_arguments['project_id'] = project_id
    else:
        config_arguments['project_id'] = 0
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Mixpanel configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Mixpanel configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
