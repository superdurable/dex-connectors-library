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


# QueryChartInput identifies a saved chart by its URL ID.
@dataclass(frozen=True, slots=True)
class QueryChartInput:
    # ChartID is the segment after /chart/ in an Amplitude chart URL.
    chart_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chartID'})


setattr(QueryChartInput, '__module__', 'dex_connectors.amplitude.models')


# ChartResult contains bounded provider JSON for one saved chart.
@dataclass(frozen=True, slots=True)
class ChartResult:
    # ChartID is the requested chart.
    chart_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chartID'})
    # DataJSON is the chart's data object encoded as compact JSON; its shape depends on chart type.
    data_json: str = _dataclass_field(default='', metadata={'dex_json_name': 'dataJSON'})


setattr(ChartResult, '__module__', 'dex_connectors.amplitude.models')


# ActiveUserCountsInput selects a date range and active or new user metric.
@dataclass(frozen=True, slots=True)
class ActiveUserCountsInput:
    # StartDate is the first included date in YYYYMMDD format.
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate'})
    # EndDate is the last included date in YYYYMMDD format.
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})
    # Metric is active or new; blank uses active.
    metric: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # IntervalDays is 1, 7, or 30; zero uses 1.
    interval_days: int = _dataclass_field(default=0, metadata={'dex_json_name': 'intervalDays', 'dex_json_omit_default': True})


setattr(ActiveUserCountsInput, '__module__', 'dex_connectors.amplitude.models')


# ActiveUserCounts contains unsegmented user counts in provider date order.
@dataclass(frozen=True, slots=True)
class ActiveUserCounts:
    # StartDate is the requested first date.
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate'})
    # EndDate is the requested last date.
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})
    # Metric is active or new.
    metric: str = ''
    # IntervalDays is the provider grouping interval.
    interval_days: int = _dataclass_field(default=0, metadata={'dex_json_name': 'intervalDays'})
    # Dates are provider date labels in YYYY-MM-DD format.
    dates: tuple[str, ...] = ()
    # Series are counts aligned with Dates.
    series: tuple[tuple[float, ...], ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'dates', _replace_nil_slices(self.dates, 1))
        object.__setattr__(self, 'series', _replace_nil_slices(self.series, 2))


ActiveUserCounts.__annotations__['dates'] = tuple[str, ...] | None
ActiveUserCounts.__dataclass_fields__['dates'].type = tuple[str, ...] | None
ActiveUserCounts.__annotations__['series'] = tuple[tuple[float, ...] | None, ...] | None
ActiveUserCounts.__dataclass_fields__['series'].type = tuple[tuple[float, ...] | None, ...] | None
setattr(ActiveUserCounts, '__module__', 'dex_connectors.amplitude.models')


# GetUserActivityInput selects a bounded page of activity by Amplitude's numeric ID.
@dataclass(frozen=True, slots=True)
class GetUserActivityInput:
    # AmplitudeID is the numeric ID returned by Amplitude User Lookup.
    amplitude_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'amplitudeID'})
    # Offset is the zero-based offset from the most recent event.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the requested number of events, 1–1000; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Direction is latest or earliest; blank uses latest.
    direction: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(GetUserActivityInput, '__module__', 'dex_connectors.amplitude.models')


# UserActivity contains selected counts and event names without arbitrary event properties.
@dataclass(frozen=True, slots=True)
class UserActivity:
    # AmplitudeID is the requested numeric ID.
    amplitude_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'amplitudeID'})
    # UserID is the associated user ID.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userID'})
    # EventCount is the user's lifetime event count.
    event_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'eventCount'})
    # SessionCount is the user's lifetime session count.
    session_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sessionCount'})
    # ReturnedEvents is the number of events in this response.
    returned_events: int = _dataclass_field(default=0, metadata={'dex_json_name': 'returnedEvents'})
    # EventTypes are event names in provider order; event property payloads are not copied.
    event_types: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'eventTypes', 'dex_json_omit_default': True})


setattr(UserActivity, '__module__', 'dex_connectors.amplitude.models')


# UnsetUserPropertyInput removes one user property from future events.
@dataclass(frozen=True, slots=True)
class UnsetUserPropertyInput:
    # UserID is the existing Amplitude user ID.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userID'})
    # PropertyName names the user property to remove.
    property_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'propertyName'})


setattr(UnsetUserPropertyInput, '__module__', 'dex_connectors.amplitude.models')


# IdentifiedUser identifies a user and the property whose value was set.
@dataclass(frozen=True, slots=True)
class IdentifiedUser:
    # UserID is the input user ID.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userID'})
    # PropertyName is the updated property name.
    property_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'propertyName'})


setattr(IdentifiedUser, '__module__', 'dex_connectors.amplitude.models')


# TrackEventInput uploads one event for an existing or new Amplitude user.
@dataclass(frozen=True, slots=True)
class TrackEventInput:
    # UserID is a non-secret project user ID of at least five UTF-8 bytes.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userID'})
    # EventType is the nonempty event name visible in Amplitude's event catalog.
    event_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventType'})
    # EventProperties are optional string properties; blank map sends no properties.
    event_properties: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_name': 'eventProperties', 'dex_json_omit_default': True})


setattr(TrackEventInput, '__module__', 'dex_connectors.amplitude.models')


# TrackedEvent identifies the event accepted by Amplitude.
@dataclass(frozen=True, slots=True)
class TrackedEvent:
    # UserID is the input user ID.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userID'})
    # EventType is the input event name.
    event_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventType'})
    # InsertID is the stable Dex-derived ID Amplitude uses to deduplicate retries for seven days.
    insert_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'insertID'})


setattr(TrackedEvent, '__module__', 'dex_connectors.amplitude.models')


# IdentifyUserInput absolutely sets one string user property.
@dataclass(frozen=True, slots=True)
class IdentifyUserInput:
    # UserID is a non-secret Amplitude user ID.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userID'})
    # PropertyName is a user property shown in Amplitude User Lookup.
    property_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'propertyName'})
    # PropertyValue replaces the current string value; blank sets the empty string.
    property_value: str = _dataclass_field(default='', metadata={'dex_json_name': 'propertyValue'})


setattr(IdentifyUserInput, '__module__', 'dex_connectors.amplitude.models')


# SearchUsersInput identifies a user by ID, device ID, Amplitude ID, or user ID prefix.
@dataclass(frozen=True, slots=True)
class SearchUsersInput:
    # User is the non-secret search term accepted by Amplitude User Search.
    user: str = ''


setattr(SearchUsersInput, '__module__', 'dex_connectors.amplitude.models')


# UserSearchPage contains the matched user IDs and Amplitude's match type.
@dataclass(frozen=True, slots=True)
class UserSearchPage:
    # User is the search term supplied to Amplitude.
    user: str = ''
    # UserIDs are the matched user IDs in provider order.
    user_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'userIDs'})
    # MatchType names the matching strategy reported by Amplitude.
    match_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'matchType'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'user_ids', _replace_nil_slices(self.user_ids, 1))


UserSearchPage.__annotations__['user_ids'] = tuple[str, ...] | None
UserSearchPage.__dataclass_fields__['user_ids'].type = tuple[str, ...] | None
setattr(UserSearchPage, '__module__', 'dex_connectors.amplitude.models')
