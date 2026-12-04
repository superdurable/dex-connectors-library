# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Mixpanel saved cohorts through the static project connection."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.mixpanel import (
    Connection,
    ListSavedCohortsInput,
    SavedCohorts,
    new_list_saved_cohorts_step,
)

CONNECTION_NAME = "mixpanel"


@dataclass(frozen=True, slots=True)
class CohortRequest:
    """Maximum number of cohorts to return, from 1 through 1000."""

    limit: int


# dex:group group-id:saved-cohorts group-label:"Saved cohorts"
# dex:explanation text:"Forward the input to the configured Mixpanel query."
class _Start(dex.Step[CohortRequest]):
    def execute(self, context: dex.Context, input: CohortRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ListMixpanelSavedCohorts"), input)


# dex:group group-id:saved-cohorts group-label:"Saved cohorts"
# dex:explanation text:"Complete with the projected Mixpanel metadata."
class _Complete(dex.Step[QueryResult[SavedCohorts]]):
    def execute(self, context: dex.Context, input: QueryResult[SavedCohorts]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SavedCohortsFlow(dex.Flow[CohortRequest]):
    """List a bounded number of saved cohorts in provider order."""

    def __init__(self, connection: Connection) -> None:
        self._start = _Start()
        self._complete = _Complete()
        self._query = new_list_saved_cohorts_step(
            step_type="ListMixpanelSavedCohorts",
            step_input_type=CohortRequest,
            annotations={
                "groupId": "saved-cohorts",
                "groupLabel": "Saved cohorts",
                "explanation": "List a bounded number of saved cohorts in provider order.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: ListSavedCohortsInput(request.limit),
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the Flow type used to start the example."""
        return "MixpanelSavedCohorts"

    def get_steps(self) -> dex.StepList[CohortRequest]:
        """Register the query between its start and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._query, self._complete)
