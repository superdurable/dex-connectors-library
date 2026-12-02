# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_ACTIVE_USER_COUNTS_DEFINITION, GET_USER_ACTIVITY_DEFINITION, IDENTIFY_USER_DEFINITION, QUERY_CHART_DEFINITION, SEARCH_USERS_DEFINITION, TRACK_EVENT_DEFINITION, UNSET_USER_PROPERTY_DEFINITION
from ..models import ActiveUserCounts, ActiveUserCountsInput, ChartResult, GetUserActivityInput, IdentifiedUser, IdentifyUserInput, QueryChartInput, SearchUsersInput, TrackEventInput, TrackedEvent, UnsetUserPropertyInput, UserActivity, UserSearchPage

class Connection:

    __slots__ = ('_query_chart', '_get_active_user_counts', '_get_user_activity', '_unset_user_property', '_track_event', '_identify_user', '_search_users', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        query_chart: Query[QueryChartInput, ChartResult],
        get_active_user_counts: Query[ActiveUserCountsInput, ActiveUserCounts],
        get_user_activity: Query[GetUserActivityInput, UserActivity],
        unset_user_property: Mutation[UnsetUserPropertyInput, IdentifiedUser],
        track_event: Mutation[TrackEventInput, TrackedEvent],
        identify_user: Mutation[IdentifyUserInput, IdentifiedUser],
        search_users: Query[SearchUsersInput, UserSearchPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or query_chart is None or get_active_user_counts is None or get_user_activity is None or unset_user_property is None or track_event is None or identify_user is None or search_users is None:
            raise ValueError("Amplitude connection provider and operations are required")
        if query_chart.definition().operation != QUERY_CHART_DEFINITION.operation:
            raise ValueError("Amplitude connection operation identity differs")
        if get_active_user_counts.definition().operation != GET_ACTIVE_USER_COUNTS_DEFINITION.operation:
            raise ValueError("Amplitude connection operation identity differs")
        if get_user_activity.definition().operation != GET_USER_ACTIVITY_DEFINITION.operation:
            raise ValueError("Amplitude connection operation identity differs")
        if unset_user_property.definition().operation != UNSET_USER_PROPERTY_DEFINITION.operation:
            raise ValueError("Amplitude connection operation identity differs")
        if track_event.definition().operation != TRACK_EVENT_DEFINITION.operation:
            raise ValueError("Amplitude connection operation identity differs")
        if identify_user.definition().operation != IDENTIFY_USER_DEFINITION.operation:
            raise ValueError("Amplitude connection operation identity differs")
        if search_users.definition().operation != SEARCH_USERS_DEFINITION.operation:
            raise ValueError("Amplitude connection operation identity differs")
        self.reference = reference
        self._query_chart = query_chart
        self._get_active_user_counts = get_active_user_counts
        self._get_user_activity = get_user_activity
        self._unset_user_property = unset_user_property
        self._track_event = track_event
        self._identify_user = identify_user
        self._search_users = search_users
        self._client = client

    def query_chart(self) -> Query[QueryChartInput, ChartResult]:
        return self._query_chart

    def get_active_user_counts(self) -> Query[ActiveUserCountsInput, ActiveUserCounts]:
        return self._get_active_user_counts

    def get_user_activity(self) -> Query[GetUserActivityInput, UserActivity]:
        return self._get_user_activity

    def unset_user_property(self) -> Mutation[UnsetUserPropertyInput, IdentifiedUser]:
        return self._unset_user_property

    def track_event(self) -> Mutation[TrackEventInput, TrackedEvent]:
        return self._track_event

    def identify_user(self) -> Mutation[IdentifyUserInput, IdentifiedUser]:
        return self._identify_user

    def search_users(self) -> Query[SearchUsersInput, UserSearchPage]:
        return self._search_users

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "amplitude.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Amplitude connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.amplitude.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Amplitude client is required")
    return Connection(reference, client.query_chart(), client.get_active_user_counts(), client.get_user_activity(), client.unset_user_property(), client.track_event(), client.identify_user(), client.search_users(), client)

setattr(new_connection, '__module__', 'dex_connectors.amplitude.connection')


def new_connection_with_operations(
    query_chart: Query[QueryChartInput, ChartResult],
    get_active_user_counts: Query[ActiveUserCountsInput, ActiveUserCounts],
    get_user_activity: Query[GetUserActivityInput, UserActivity],
    unset_user_property: Mutation[UnsetUserPropertyInput, IdentifiedUser],
    track_event: Mutation[TrackEventInput, TrackedEvent],
    identify_user: Mutation[IdentifyUserInput, IdentifiedUser],
    search_users: Query[SearchUsersInput, UserSearchPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, query_chart, get_active_user_counts, get_user_activity, unset_user_property, track_event, identify_user, search_users)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.amplitude.connection')


class CredentialMaterialError(ValueError):
    "Stored Amplitude credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Amplitude stored credential does not match the connector credential fields")
        if set(material) - set(('apiKey', 'secretKey')):
            raise CredentialMaterialError("Amplitude stored credential does not match the connector credential fields")
        api_key = material.get("apiKey")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Amplitude credential apiKey has an invalid type")
        secret_key = material.get("secretKey")
        if secret_key is not None and not (isinstance(secret_key, str)):
            raise CredentialMaterialError("Amplitude credential secretKey has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Amplitude credential apiKey is required")
        if not secret_key:
            raise CredentialMaterialError("Amplitude credential secretKey is required")
        return Credentials(SecretString(api_key), SecretString(secret_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Amplitude connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Amplitude project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Amplitude project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.amplitude.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Amplitude configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Amplitude configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Amplitude configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Amplitude configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
