# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ActiveUserCounts, ActiveUserCountsInput, ChartResult, GetUserActivityInput, IdentifiedUser, IdentifyUserInput, QueryChartInput, SearchUsersInput, TrackEventInput, TrackedEvent, UnsetUserPropertyInput, UserActivity, UserSearchPage
from .definitions import CONNECTOR_ID, COUNTED, DEFECT, FOUND, GET_ACTIVE_USER_COUNTS_DEFINITION, GET_USER_ACTIVITY_DEFINITION, IDENTIFIED, IDENTIFY_USER_DEFINITION, INVALID_RESPONSE, MISSING, PROVIDER_REJECTED, QUERY_CHART_DEFINITION, SEARCHED, SEARCH_USERS_DEFINITION, TRACKED, TRACK_EVENT_DEFINITION, UNSET, UNSET_USER_PROPERTY_DEFINITION

def query_chart_found(value: ChartResult, failure: Failure | None = None) -> Case[ChartResult]:
    return Case.branch_result(FOUND, value, failure)

setattr(query_chart_found, '__module__', "dex_connectors.amplitude.amplitudemock")

def query_chart_missing(value: ChartResult, failure: Failure | None = None) -> Case[ChartResult]:
    return Case.branch_result(MISSING, value, failure)

setattr(query_chart_missing, '__module__', "dex_connectors.amplitude.amplitudemock")

def query_chart_provider_rejected(value: ChartResult, failure: Failure | None = None) -> Case[ChartResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(query_chart_provider_rejected, '__module__', "dex_connectors.amplitude.amplitudemock")

def query_chart_invalid_response(value: ChartResult, failure: Failure | None = None) -> Case[ChartResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(query_chart_invalid_response, '__module__', "dex_connectors.amplitude.amplitudemock")

def query_chart_defect(value: ChartResult, failure: Failure | None = None) -> Case[ChartResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(query_chart_defect, '__module__', "dex_connectors.amplitude.amplitudemock")

def query_chart_retry(failure: Failure, after_seconds: float = 0) -> Case[ChartResult]:
    return Case.retry(failure, after_seconds)

setattr(query_chart_retry, '__module__', "dex_connectors.amplitude.amplitudemock")

def query_chart_chart_default() -> Case[ChartResult]:
    return Case.branch_result(FOUND, ChartResult(chart_id='abc123', data_json='{"series":[[1,2]],"xValues":["2026-11-01","2026-11-02"]}'))

setattr(query_chart_chart_default, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_active_user_counts_counted(value: ActiveUserCounts, failure: Failure | None = None) -> Case[ActiveUserCounts]:
    return Case.branch_result(COUNTED, value, failure)

setattr(get_active_user_counts_counted, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_active_user_counts_provider_rejected(value: ActiveUserCounts, failure: Failure | None = None) -> Case[ActiveUserCounts]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_active_user_counts_provider_rejected, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_active_user_counts_invalid_response(value: ActiveUserCounts, failure: Failure | None = None) -> Case[ActiveUserCounts]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_active_user_counts_invalid_response, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_active_user_counts_defect(value: ActiveUserCounts, failure: Failure | None = None) -> Case[ActiveUserCounts]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_active_user_counts_defect, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_active_user_counts_retry(failure: Failure, after_seconds: float = 0) -> Case[ActiveUserCounts]:
    return Case.retry(failure, after_seconds)

setattr(get_active_user_counts_retry, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_active_user_counts_counts_default() -> Case[ActiveUserCounts]:
    return Case.branch_result(COUNTED, ActiveUserCounts(start_date='20261101', end_date='20261102', metric='active', interval_days=1, dates=('2026-11-01', '2026-11-02'), series=((42, 51),)))

setattr(get_active_user_counts_counts_default, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_user_activity_found(value: UserActivity, failure: Failure | None = None) -> Case[UserActivity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_activity_found, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_user_activity_missing(value: UserActivity, failure: Failure | None = None) -> Case[UserActivity]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_user_activity_missing, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_user_activity_provider_rejected(value: UserActivity, failure: Failure | None = None) -> Case[UserActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_activity_provider_rejected, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_user_activity_invalid_response(value: UserActivity, failure: Failure | None = None) -> Case[UserActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_activity_invalid_response, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_user_activity_defect(value: UserActivity, failure: Failure | None = None) -> Case[UserActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_activity_defect, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_user_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[UserActivity]:
    return Case.retry(failure, after_seconds)

setattr(get_user_activity_retry, '__module__', "dex_connectors.amplitude.amplitudemock")

def get_user_activity_user_activity_default() -> Case[UserActivity]:
    return Case.branch_result(FOUND, UserActivity(amplitude_id='12345', user_id='example-user', event_count=142, session_count=23, returned_events=2))

setattr(get_user_activity_user_activity_default, '__module__', "dex_connectors.amplitude.amplitudemock")

def unset_user_property_unset(value: IdentifiedUser, failure: Failure | None = None) -> Case[IdentifiedUser]:
    return Case.branch_result(UNSET, value, failure)

setattr(unset_user_property_unset, '__module__', "dex_connectors.amplitude.amplitudemock")

def unset_user_property_provider_rejected(value: IdentifiedUser, failure: Failure | None = None) -> Case[IdentifiedUser]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unset_user_property_provider_rejected, '__module__', "dex_connectors.amplitude.amplitudemock")

def unset_user_property_defect(value: IdentifiedUser, failure: Failure | None = None) -> Case[IdentifiedUser]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unset_user_property_defect, '__module__', "dex_connectors.amplitude.amplitudemock")

def unset_user_property_retry(failure: Failure, after_seconds: float = 0) -> Case[IdentifiedUser]:
    return Case.retry(failure, after_seconds)

setattr(unset_user_property_retry, '__module__', "dex_connectors.amplitude.amplitudemock")

def unset_user_property_unset_default() -> Case[IdentifiedUser]:
    return Case.branch_result(UNSET, IdentifiedUser(user_id='example-user', property_name='oldPlan'))

setattr(unset_user_property_unset_default, '__module__', "dex_connectors.amplitude.amplitudemock")

def track_event_tracked(value: TrackedEvent, failure: Failure | None = None) -> Case[TrackedEvent]:
    return Case.branch_result(TRACKED, value, failure)

setattr(track_event_tracked, '__module__', "dex_connectors.amplitude.amplitudemock")

def track_event_provider_rejected(value: TrackedEvent, failure: Failure | None = None) -> Case[TrackedEvent]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(track_event_provider_rejected, '__module__', "dex_connectors.amplitude.amplitudemock")

def track_event_defect(value: TrackedEvent, failure: Failure | None = None) -> Case[TrackedEvent]:
    return Case.branch_result(DEFECT, value, failure)

setattr(track_event_defect, '__module__', "dex_connectors.amplitude.amplitudemock")

def track_event_retry(failure: Failure, after_seconds: float = 0) -> Case[TrackedEvent]:
    return Case.retry(failure, after_seconds)

setattr(track_event_retry, '__module__', "dex_connectors.amplitude.amplitudemock")

def track_event_tracked_default() -> Case[TrackedEvent]:
    return Case.branch_result(TRACKED, TrackedEvent(user_id='example-user', event_type='purchase', insert_id='example-insert-id'))

setattr(track_event_tracked_default, '__module__', "dex_connectors.amplitude.amplitudemock")

def identify_user_identified(value: IdentifiedUser, failure: Failure | None = None) -> Case[IdentifiedUser]:
    return Case.branch_result(IDENTIFIED, value, failure)

setattr(identify_user_identified, '__module__', "dex_connectors.amplitude.amplitudemock")

def identify_user_provider_rejected(value: IdentifiedUser, failure: Failure | None = None) -> Case[IdentifiedUser]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(identify_user_provider_rejected, '__module__', "dex_connectors.amplitude.amplitudemock")

def identify_user_defect(value: IdentifiedUser, failure: Failure | None = None) -> Case[IdentifiedUser]:
    return Case.branch_result(DEFECT, value, failure)

setattr(identify_user_defect, '__module__', "dex_connectors.amplitude.amplitudemock")

def identify_user_retry(failure: Failure, after_seconds: float = 0) -> Case[IdentifiedUser]:
    return Case.retry(failure, after_seconds)

setattr(identify_user_retry, '__module__', "dex_connectors.amplitude.amplitudemock")

def identify_user_identified_default() -> Case[IdentifiedUser]:
    return Case.branch_result(IDENTIFIED, IdentifiedUser(user_id='example-user', property_name='plan'))

setattr(identify_user_identified_default, '__module__', "dex_connectors.amplitude.amplitudemock")

def search_users_searched(value: UserSearchPage, failure: Failure | None = None) -> Case[UserSearchPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_users_searched, '__module__', "dex_connectors.amplitude.amplitudemock")

def search_users_provider_rejected(value: UserSearchPage, failure: Failure | None = None) -> Case[UserSearchPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_users_provider_rejected, '__module__', "dex_connectors.amplitude.amplitudemock")

def search_users_invalid_response(value: UserSearchPage, failure: Failure | None = None) -> Case[UserSearchPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_users_invalid_response, '__module__', "dex_connectors.amplitude.amplitudemock")

def search_users_defect(value: UserSearchPage, failure: Failure | None = None) -> Case[UserSearchPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_users_defect, '__module__', "dex_connectors.amplitude.amplitudemock")

def search_users_retry(failure: Failure, after_seconds: float = 0) -> Case[UserSearchPage]:
    return Case.retry(failure, after_seconds)

setattr(search_users_retry, '__module__', "dex_connectors.amplitude.amplitudemock")

def search_users_searched_default() -> Case[UserSearchPage]:
    return Case.branch_result(SEARCHED, UserSearchPage(user='example-user', user_ids=('example-user',), match_type='match_user_or_device_id'))

setattr(search_users_searched_default, '__module__', "dex_connectors.amplitude.amplitudemock")


class Mock:

    def __init__(self, connection_name: str = "amplitude") -> None:
        self.query_chart_script: Query[QueryChartInput, ChartResult] = Query(QUERY_CHART_DEFINITION)
        self.query_chart_script.default(query_chart_chart_default())
        self.get_active_user_counts_script: Query[ActiveUserCountsInput, ActiveUserCounts] = Query(GET_ACTIVE_USER_COUNTS_DEFINITION)
        self.get_active_user_counts_script.default(get_active_user_counts_counts_default())
        self.get_user_activity_script: Query[GetUserActivityInput, UserActivity] = Query(GET_USER_ACTIVITY_DEFINITION)
        self.get_user_activity_script.default(get_user_activity_user_activity_default())
        self.unset_user_property_script: Mutation[UnsetUserPropertyInput, IdentifiedUser] = Mutation(UNSET_USER_PROPERTY_DEFINITION)
        self.unset_user_property_script.default(unset_user_property_unset_default())
        self.track_event_script: Mutation[TrackEventInput, TrackedEvent] = Mutation(TRACK_EVENT_DEFINITION)
        self.track_event_script.default(track_event_tracked_default())
        self.identify_user_script: Mutation[IdentifyUserInput, IdentifiedUser] = Mutation(IDENTIFY_USER_DEFINITION)
        self.identify_user_script.default(identify_user_identified_default())
        self.search_users_script: Query[SearchUsersInput, UserSearchPage] = Query(SEARCH_USERS_DEFINITION)
        self.search_users_script.default(search_users_searched_default())
        self._connection = new_connection_with_operations(
            query_chart=self.query_chart_script,
            get_active_user_counts=self.get_active_user_counts_script,
            get_user_activity=self.get_user_activity_script,
            unset_user_property=self.unset_user_property_script,
            track_event=self.track_event_script,
            identify_user=self.identify_user_script,
            search_users=self.search_users_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amplitude.amplitudemock")

__all__ = [
    "Mock",
    "query_chart_found",
    "query_chart_missing",
    "query_chart_provider_rejected",
    "query_chart_invalid_response",
    "query_chart_defect",
    "query_chart_retry",
    "query_chart_chart_default",
    "get_active_user_counts_counted",
    "get_active_user_counts_provider_rejected",
    "get_active_user_counts_invalid_response",
    "get_active_user_counts_defect",
    "get_active_user_counts_retry",
    "get_active_user_counts_counts_default",
    "get_user_activity_found",
    "get_user_activity_missing",
    "get_user_activity_provider_rejected",
    "get_user_activity_invalid_response",
    "get_user_activity_defect",
    "get_user_activity_retry",
    "get_user_activity_user_activity_default",
    "unset_user_property_unset",
    "unset_user_property_provider_rejected",
    "unset_user_property_defect",
    "unset_user_property_retry",
    "unset_user_property_unset_default",
    "track_event_tracked",
    "track_event_provider_rejected",
    "track_event_defect",
    "track_event_retry",
    "track_event_tracked_default",
    "identify_user_identified",
    "identify_user_provider_rejected",
    "identify_user_defect",
    "identify_user_retry",
    "identify_user_identified_default",
    "search_users_searched",
    "search_users_provider_rejected",
    "search_users_invalid_response",
    "search_users_defect",
    "search_users_retry",
    "search_users_searched_default",
]
