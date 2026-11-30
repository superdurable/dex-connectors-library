# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import EventImportResult, ExportEventsInput, ExportedEvent, ExportedEvents, ListSavedCohortsInput, QueriedProfiles, QueryProfilesInput, SavedCohort, SavedCohorts, TrackEventInput
from .definitions import CONNECTOR_ID, DEFECT, EXPORTED, EXPORT_EVENTS_DEFINITION, IMPORTED, INVALID_RESPONSE, LISTED, LIST_SAVED_COHORTS_DEFINITION, PROVIDER_REJECTED, QUERIED, QUERY_PROFILES_DEFINITION, TRACK_EVENT_DEFINITION

def track_event_imported(value: EventImportResult, failure: Failure | None = None) -> Case[EventImportResult]:
    return Case.branch_result(IMPORTED, value, failure)

setattr(track_event_imported, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def track_event_provider_rejected(value: EventImportResult, failure: Failure | None = None) -> Case[EventImportResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(track_event_provider_rejected, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def track_event_invalid_response(value: EventImportResult, failure: Failure | None = None) -> Case[EventImportResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(track_event_invalid_response, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def track_event_defect(value: EventImportResult, failure: Failure | None = None) -> Case[EventImportResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(track_event_defect, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def track_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventImportResult]:
    return Case.retry(failure, after_seconds)

setattr(track_event_retry, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def track_event_imported_default_event() -> Case[EventImportResult]:
    return Case.branch_result(IMPORTED, EventImportResult(imported=True))

setattr(track_event_imported_default_event, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def export_events_exported(value: ExportedEvents, failure: Failure | None = None) -> Case[ExportedEvents]:
    return Case.branch_result(EXPORTED, value, failure)

setattr(export_events_exported, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def export_events_provider_rejected(value: ExportedEvents, failure: Failure | None = None) -> Case[ExportedEvents]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(export_events_provider_rejected, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def export_events_invalid_response(value: ExportedEvents, failure: Failure | None = None) -> Case[ExportedEvents]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(export_events_invalid_response, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def export_events_defect(value: ExportedEvents, failure: Failure | None = None) -> Case[ExportedEvents]:
    return Case.branch_result(DEFECT, value, failure)

setattr(export_events_defect, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def export_events_retry(failure: Failure, after_seconds: float = 0) -> Case[ExportedEvents]:
    return Case.retry(failure, after_seconds)

setattr(export_events_retry, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def export_events_exported_default_events() -> Case[ExportedEvents]:
    return Case.branch_result(EXPORTED, ExportedEvents(events=(ExportedEvent(event='Signed Up', distinct_id='member-1', time=1793232000, insert_id='4b5d3f33-2e21-4c1c-b392-2dae2a74a2ed'),)))

setattr(export_events_exported_default_events, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def query_profiles_queried(value: QueriedProfiles, failure: Failure | None = None) -> Case[QueriedProfiles]:
    return Case.branch_result(QUERIED, value, failure)

setattr(query_profiles_queried, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def query_profiles_provider_rejected(value: QueriedProfiles, failure: Failure | None = None) -> Case[QueriedProfiles]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(query_profiles_provider_rejected, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def query_profiles_invalid_response(value: QueriedProfiles, failure: Failure | None = None) -> Case[QueriedProfiles]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(query_profiles_invalid_response, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def query_profiles_defect(value: QueriedProfiles, failure: Failure | None = None) -> Case[QueriedProfiles]:
    return Case.branch_result(DEFECT, value, failure)

setattr(query_profiles_defect, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def query_profiles_retry(failure: Failure, after_seconds: float = 0) -> Case[QueriedProfiles]:
    return Case.retry(failure, after_seconds)

setattr(query_profiles_retry, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def query_profiles_queried_default_profile() -> Case[QueriedProfiles]:
    return Case.branch_result(QUERIED, QueriedProfiles(distinct_ids=('member-1',)))

setattr(query_profiles_queried_default_profile, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def list_saved_cohorts_listed(value: SavedCohorts, failure: Failure | None = None) -> Case[SavedCohorts]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_saved_cohorts_listed, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def list_saved_cohorts_provider_rejected(value: SavedCohorts, failure: Failure | None = None) -> Case[SavedCohorts]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_saved_cohorts_provider_rejected, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def list_saved_cohorts_invalid_response(value: SavedCohorts, failure: Failure | None = None) -> Case[SavedCohorts]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_saved_cohorts_invalid_response, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def list_saved_cohorts_defect(value: SavedCohorts, failure: Failure | None = None) -> Case[SavedCohorts]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_saved_cohorts_defect, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def list_saved_cohorts_retry(failure: Failure, after_seconds: float = 0) -> Case[SavedCohorts]:
    return Case.retry(failure, after_seconds)

setattr(list_saved_cohorts_retry, '__module__', "dex_connectors.mixpanel.mixpanelmock")

def list_saved_cohorts_listed_default_cohorts() -> Case[SavedCohorts]:
    return Case.branch_result(LISTED, SavedCohorts(cohorts=(SavedCohort(id=1000, name='Signup', count=150),)))

setattr(list_saved_cohorts_listed_default_cohorts, '__module__', "dex_connectors.mixpanel.mixpanelmock")


class Mock:

    def __init__(self, connection_name: str = "mixpanel") -> None:
        self.track_event_script: Mutation[TrackEventInput, EventImportResult] = Mutation(TRACK_EVENT_DEFINITION)
        self.track_event_script.default(track_event_imported_default_event())
        self.export_events_script: Query[ExportEventsInput, ExportedEvents] = Query(EXPORT_EVENTS_DEFINITION)
        self.export_events_script.default(export_events_exported_default_events())
        self.query_profiles_script: Query[QueryProfilesInput, QueriedProfiles] = Query(QUERY_PROFILES_DEFINITION)
        self.query_profiles_script.default(query_profiles_queried_default_profile())
        self.list_saved_cohorts_script: Query[ListSavedCohortsInput, SavedCohorts] = Query(LIST_SAVED_COHORTS_DEFINITION)
        self.list_saved_cohorts_script.default(list_saved_cohorts_listed_default_cohorts())
        self._connection = new_connection_with_operations(
            track_event=self.track_event_script,
            export_events=self.export_events_script,
            query_profiles=self.query_profiles_script,
            list_saved_cohorts=self.list_saved_cohorts_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.mixpanel.mixpanelmock")

__all__ = [
    "Mock",
    "track_event_imported",
    "track_event_provider_rejected",
    "track_event_invalid_response",
    "track_event_defect",
    "track_event_retry",
    "track_event_imported_default_event",
    "export_events_exported",
    "export_events_provider_rejected",
    "export_events_invalid_response",
    "export_events_defect",
    "export_events_retry",
    "export_events_exported_default_events",
    "query_profiles_queried",
    "query_profiles_provider_rejected",
    "query_profiles_invalid_response",
    "query_profiles_defect",
    "query_profiles_retry",
    "query_profiles_queried_default_profile",
    "list_saved_cohorts_listed",
    "list_saved_cohorts_provider_rejected",
    "list_saved_cohorts_invalid_response",
    "list_saved_cohorts_defect",
    "list_saved_cohorts_retry",
    "list_saved_cohorts_listed_default_cohorts",
]
