# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Mixpanel connection and project credential binding."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Mutation as Mutation
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from ._generated import connection as _bindings
from ._generated.definitions import LIST_SAVED_COHORTS_DEFINITION, QUERY_PROFILES_DEFINITION
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import EXPORT_EVENTS_DEFINITION as EXPORT_EVENTS_DEFINITION
from .client import TRACK_EVENT_DEFINITION as TRACK_EVENT_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import EventImportResult as EventImportResult
from .models import ExportedEvents as ExportedEvents
from .models import ExportEventsInput as ExportEventsInput
from .models import ListSavedCohortsInput, QueriedProfiles, QueryProfilesInput, SavedCohorts
from .models import TrackEventInput as TrackEventInput


class Connection:
    """Bind Mixpanel operations to a connection and own its optional HTTP client."""

    __slots__ = (
        "reference",
        "_track_event",
        "_export_events",
        "_query_profiles",
        "_list_saved_cohorts",
        "_client",
    )

    def __init__(
        self,
        reference: ConnectionRef,
        track_event: Mutation[TrackEventInput, EventImportResult],
        export_events: Query[ExportEventsInput, ExportedEvents],
        client: Client | _bindings.Connection | None = None,
        *,
        query_profiles: Query[QueryProfilesInput, QueriedProfiles] | None = None,
        list_saved_cohorts: Query[ListSavedCohortsInput, SavedCohorts] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or track_event is None or export_events is None:
            raise ValueError("Mixpanel connection provider and operations are required")
        if (
            track_event.definition().operation != TRACK_EVENT_DEFINITION.operation
            or export_events.definition().operation != EXPORT_EVENTS_DEFINITION.operation
            or query_profiles is not None
            and query_profiles.definition().operation != QUERY_PROFILES_DEFINITION.operation
            or list_saved_cohorts is not None
            and list_saved_cohorts.definition().operation != LIST_SAVED_COHORTS_DEFINITION.operation
        ):
            raise ValueError("Mixpanel connection operation identity differs")
        self.reference = reference
        self._track_event = track_event
        self._export_events = export_events
        self._query_profiles = query_profiles
        self._list_saved_cohorts = list_saved_cohorts
        self._client = client

    def track_event(self) -> Mutation[TrackEventInput, EventImportResult]:
        """Return the bound event import."""
        return self._track_event

    def export_events(self) -> Query[ExportEventsInput, ExportedEvents]:
        """Return the bound raw event export."""
        return self._export_events

    def query_profiles(self) -> Query[QueryProfilesInput, QueriedProfiles]:
        """Return the profile query, raising ValueError when omitted from a custom binding."""
        if self._query_profiles is None:
            raise ValueError("queryProfiles is not bound to this Mixpanel connection")
        return self._query_profiles

    def list_saved_cohorts(self) -> Query[ListSavedCohortsInput, SavedCohorts]:
        """Return the cohort query, raising ValueError when omitted from a custom binding."""
        if self._list_saved_cohorts is None:
            raise ValueError("listSavedCohorts is not bound to this Mixpanel connection")
        return self._list_saved_cohorts

    async def aclose(self) -> None:
        """Close the owned provider client after Worker shutdown."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "mixpanel.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Mixpanel connections cannot be serialized")


def new_connection_with_operations(
    track_event: Mutation[TrackEventInput, EventImportResult],
    export_events: Query[ExportEventsInput, ExportedEvents],
    reference: ConnectionRef,
    *,
    query_profiles: Query[QueryProfilesInput, QueriedProfiles] | None = None,
    list_saved_cohorts: Query[ListSavedCohortsInput, SavedCohorts] | None = None,
) -> Connection:
    """Bind custom operations. Event-only callers may omit both query bindings."""
    return Connection(
        reference,
        track_event,
        export_events,
        query_profiles=query_profiles,
        list_saved_cohorts=list_saved_cohorts,
    )


def _owned_connection(bindings: _bindings.Connection) -> Connection:
    return Connection(
        bindings.reference,
        bindings.track_event(),
        bindings.export_events(),
        bindings,
        query_profiles=bindings.query_profiles(),
        list_saved_cohorts=bindings.list_saved_cohorts(),
    )


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all provider operations and close their shared client with this connection."""
    return _owned_connection(_bindings.new_connection(client, reference))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Open project settings and resolve the current service account on each call."""
    return _owned_connection(_bindings.new_project_connection(project, connection_name, http_client))
