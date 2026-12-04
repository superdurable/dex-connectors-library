# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Mixpanel profile query through the static project connection."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.mixpanel import Connection, QueriedProfiles, QueryProfilesInput, new_query_profiles_step

CONNECTION_NAME = "mixpanel"


@dataclass(frozen=True, slots=True)
class ProfileRequest:
    """The distinct ID as displayed on a Mixpanel user profile."""

    distinctID: str


# dex:group group-id:profile-query group-label:"Profile query"
# dex:explanation text:"Forward the input to the configured Mixpanel query."
class _Start(dex.Step[ProfileRequest]):
    def execute(self, context: dex.Context, input: ProfileRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("QueryMixpanelProfile"), input)


# dex:group group-id:profile-query group-label:"Profile query"
# dex:explanation text:"Complete with the projected Mixpanel metadata."
class _Complete(dex.Step[QueryResult[QueriedProfiles]]):
    def execute(self, context: dex.Context, input: QueryResult[QueriedProfiles]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ProfileQueryFlow(dex.Flow[ProfileRequest]):
    """Query one distinct ID and discard private profile properties."""

    def __init__(self, connection: Connection) -> None:
        self._start = _Start()
        self._complete = _Complete()
        self._query = new_query_profiles_step(
            step_type="QueryMixpanelProfile",
            step_input_type=ProfileRequest,
            annotations={
                "groupId": "profile-query",
                "groupLabel": "Profile query",
                "explanation": "Query one distinct ID and discard private profile properties.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: QueryProfilesInput(request.distinctID),
            queried=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the Flow type used to start the example."""
        return "MixpanelProfileQuery"

    def get_steps(self) -> dex.StepList[ProfileRequest]:
        """Register the query between its start and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._query, self._complete)
