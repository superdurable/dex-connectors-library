# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Failure as Failure
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Case as _Case
from dex_connectors.sdk.connectormock import Mutation as Mutation
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import export_events_exported as export_events_exported
from .._generated.mock import export_events_exported_default_events as _export_events_exported_default_events
from .._generated.mock import (
    list_saved_cohorts_defect as list_saved_cohorts_defect,
)
from .._generated.mock import (
    list_saved_cohorts_invalid_response as list_saved_cohorts_invalid_response,
)
from .._generated.mock import (
    list_saved_cohorts_listed as list_saved_cohorts_listed,
)
from .._generated.mock import (
    list_saved_cohorts_listed_default_cohorts as list_saved_cohorts_listed_default_cohorts,
)
from .._generated.mock import (
    list_saved_cohorts_provider_rejected as list_saved_cohorts_provider_rejected,
)
from .._generated.mock import (
    list_saved_cohorts_retry as list_saved_cohorts_retry,
)
from .._generated.mock import (
    query_profiles_defect as query_profiles_defect,
)
from .._generated.mock import (
    query_profiles_invalid_response as query_profiles_invalid_response,
)
from .._generated.mock import (
    query_profiles_provider_rejected as query_profiles_provider_rejected,
)
from .._generated.mock import (
    query_profiles_queried as query_profiles_queried,
)
from .._generated.mock import (
    query_profiles_queried_default_profile as query_profiles_queried_default_profile,
)
from .._generated.mock import (
    query_profiles_retry as query_profiles_retry,
)
from .._generated.mock import track_event_imported as track_event_imported
from .._generated.mock import track_event_imported_default_event as _track_event_imported_default_event
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import EXPORT_EVENTS_DEFINITION as EXPORT_EVENTS_DEFINITION
from ..client import EXPORTED as EXPORTED
from ..client import IMPORTED as IMPORTED
from ..client import TRACK_EVENT_DEFINITION as TRACK_EVENT_DEFINITION
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import EventImportResult as EventImportResult
from ..models import EventImportResult as _EventImportResult
from ..models import ExportedEvent as ExportedEvent
from ..models import ExportedEvents as ExportedEvents
from ..models import ExportedEvents as _ExportedEvents
from ..models import ExportEventsInput as ExportEventsInput
from ..models import TrackEventInput as TrackEventInput


def export_events_default_answer() -> _Case[_ExportedEvents]:
    """Return the manifest's exportEvents default answer."""
    return _export_events_exported_default_events()


def track_event_default_answer() -> _Case[_EventImportResult]:
    """Return the manifest's trackEvent default answer."""
    return _track_event_imported_default_event()


__all__ = [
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

    "Mock",
    "track_event_imported",
    "track_event_default_answer",
    "export_events_exported",
    "export_events_default_answer",
]

Mock.__doc__ = "Script Mixpanel operations, defaulting to their manifest answers."

track_event_imported.__doc__ = "Script the imported route."
export_events_exported.__doc__ = "Script the exported route."
