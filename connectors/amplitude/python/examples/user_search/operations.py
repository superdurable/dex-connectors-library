# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Amplitude dashboard and ingestion Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.amplitude import (
    ActiveUserCounts,
    ActiveUserCountsInput,
    ChartResult,
    Connection,
    GetUserActivityInput,
    IdentifiedUser,
    IdentifyUserInput,
    QueryChartInput,
    TrackedEvent,
    TrackEventInput,
    UnsetUserPropertyInput,
    UserActivity,
    new_get_active_user_counts_step,
    new_get_user_activity_step,
    new_identify_user_step,
    new_query_chart_step,
    new_track_event_step,
    new_unset_user_property_step,
)

CONNECTION_NAME = "amplitude"


# dex:group group-id:amplitude group-label:"Amplitude"
# dex:explanation text:"Return the found result."
class _QueryChartCompleted(dex.Step[QueryResult[ChartResult]]):
    def get_step_type(self) -> str:
        return "AmplitudeQueryChartCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChartResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class QueryChartFlow(dex.Flow[QueryChartInput]):
    """Read one saved chart by its ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _QueryChartCompleted()
        self._operation = new_query_chart_step(
            step_type="AmplitudeQueryChart",
            step_input_type=QueryChartInput,
            annotations={
                "groupId": "amplitude",
                "groupLabel": "Amplitude",
                "explanation": "Read one saved chart by its ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmplitudeQueryChartPython"

    def get_steps(self) -> dex.StepList[QueryChartInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amplitude group-label:"Amplitude"
# dex:explanation text:"Return the counted result."
class _GetActiveUserCountsCompleted(dex.Step[QueryResult[ActiveUserCounts]]):
    def get_step_type(self) -> str:
        return "AmplitudeGetActiveUserCountsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActiveUserCounts]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetActiveUserCountsFlow(dex.Flow[ActiveUserCountsInput]):
    """Read active or new user counts by date."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetActiveUserCountsCompleted()
        self._operation = new_get_active_user_counts_step(
            step_type="AmplitudeGetActiveUserCounts",
            step_input_type=ActiveUserCountsInput,
            annotations={
                "groupId": "amplitude",
                "groupLabel": "Amplitude",
                "explanation": "Read active or new user counts by date.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            counted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmplitudeGetActiveUserCountsPython"

    def get_steps(self) -> dex.StepList[ActiveUserCountsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amplitude group-label:"Amplitude"
# dex:explanation text:"Return the found result."
class _GetUserActivityCompleted(dex.Step[QueryResult[UserActivity]]):
    def get_step_type(self) -> str:
        return "AmplitudeGetUserActivityCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UserActivity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserActivityFlow(dex.Flow[GetUserActivityInput]):
    """Read one page of user activity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserActivityCompleted()
        self._operation = new_get_user_activity_step(
            step_type="AmplitudeGetUserActivity",
            step_input_type=GetUserActivityInput,
            annotations={
                "groupId": "amplitude",
                "groupLabel": "Amplitude",
                "explanation": "Read one page of user activity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmplitudeGetUserActivityPython"

    def get_steps(self) -> dex.StepList[GetUserActivityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amplitude group-label:"Amplitude"
# dex:explanation text:"Return the tracked result."
class _TrackEventCompleted(dex.Step[MutationResult[TrackedEvent]]):
    def get_step_type(self) -> str:
        return "AmplitudeTrackEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TrackedEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TrackEventFlow(dex.Flow[TrackEventInput]):
    """Upload one event with a stable insert ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TrackEventCompleted()
        self._operation = new_track_event_step(
            step_type="AmplitudeTrackEvent",
            step_input_type=TrackEventInput,
            annotations={
                "groupId": "amplitude",
                "groupLabel": "Amplitude",
                "explanation": "Upload one event with a stable insert ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            tracked=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmplitudeTrackEventPython"

    def get_steps(self) -> dex.StepList[TrackEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amplitude group-label:"Amplitude"
# dex:explanation text:"Return the identified result."
class _IdentifyUserCompleted(dex.Step[MutationResult[IdentifiedUser]]):
    def get_step_type(self) -> str:
        return "AmplitudeIdentifyUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[IdentifiedUser]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class IdentifyUserFlow(dex.Flow[IdentifyUserInput]):
    """Replace one string user property."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _IdentifyUserCompleted()
        self._operation = new_identify_user_step(
            step_type="AmplitudeIdentifyUser",
            step_input_type=IdentifyUserInput,
            annotations={
                "groupId": "amplitude",
                "groupLabel": "Amplitude",
                "explanation": "Replace one string user property.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            identified=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmplitudeIdentifyUserPython"

    def get_steps(self) -> dex.StepList[IdentifyUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amplitude group-label:"Amplitude"
# dex:explanation text:"Return the unset result."
class _UnsetUserPropertyCompleted(dex.Step[MutationResult[IdentifiedUser]]):
    def get_step_type(self) -> str:
        return "AmplitudeUnsetUserPropertyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[IdentifiedUser]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnsetUserPropertyFlow(dex.Flow[UnsetUserPropertyInput]):
    """Remove one user property from future events."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnsetUserPropertyCompleted()
        self._operation = new_unset_user_property_step(
            step_type="AmplitudeUnsetUserProperty",
            step_input_type=UnsetUserPropertyInput,
            annotations={
                "groupId": "amplitude",
                "groupLabel": "Amplitude",
                "explanation": "Remove one user property from future events.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unset=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmplitudeUnsetUserPropertyPython"

    def get_steps(self) -> dex.StepList[UnsetUserPropertyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
