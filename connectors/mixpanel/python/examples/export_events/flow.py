# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the Mixpanel events through the static project connection."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.mixpanel import (
    Connection,
    ExportedEvents,
    ExportEventsInput,
    new_export_events_step,
)

CONNECTION_NAME = "mixpanel"


@dataclass(frozen=True, slots=True)
class ExportRequest:
    """Inclusive calendar dates in YYYY-MM-DD format and an event limit from 1 through 100."""

    fromDate: str
    toDate: str
    limit: int


# dex:group group-id:event-export group-label:"Raw event export"
# dex:explanation text:"Forward the input to the configured Mixpanel query."
class _Start(dex.Step[ExportRequest]):
    def execute(self, context: dex.Context, input: ExportRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ExportMixpanelEvents"), input)


# dex:group group-id:event-export group-label:"Raw event export"
# dex:explanation text:"Complete with the projected Mixpanel metadata."
class _Complete(dex.Step[QueryResult[ExportedEvents]]):
    def execute(self, context: dex.Context, input: QueryResult[ExportedEvents]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ExportEventsFlow(dex.Flow[ExportRequest]):
    """Export a bounded date range of event identities."""

    def __init__(self, connection: Connection) -> None:
        self._start = _Start()
        self._complete = _Complete()
        self._query = new_export_events_step(
            step_type="ExportMixpanelEvents",
            step_input_type=ExportRequest,
            annotations={
                "groupId": "event-export",
                "groupLabel": "Raw event export",
                "explanation": "Export a bounded date range of event identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: ExportEventsInput(
                request.fromDate, request.toDate, request.limit
            ),
            exported=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the Flow type used to start the example."""
        return "MixpanelEventExport"

    def get_steps(self) -> dex.StepList[ExportRequest]:
        """Register the query between its start and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._query, self._complete)
