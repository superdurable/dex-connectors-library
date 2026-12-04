# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Analytics 4 realtime report Flow using the runRealtimeReport Query."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_analytics import (
    Connection,
    ReportPage,
    RunRealtimeReportInput,
    new_run_realtime_report_step,
)

FLOW_TYPE = "GoogleAnalytics4RealtimeReportPython"
CONNECTION_NAME = "google-analytics-4"
_CALL_STEP_TYPE = "CallRunRealtimeReport"
_RESULT = dex.Attribute("google-analytics-4-python-realtime-report", ReportPage)


def map_to_operation_input(request: RunRealtimeReportInput) -> RunRealtimeReportInput:
    """Send the request unchanged."""
    return request


# dex:group group-id:google-analytics-4 group-label:"Google Analytics 4"
# dex:explanation text:"Start the Google Analytics 4 request."
class _StartRequest(dex.Step[RunRealtimeReportInput]):
    def get_step_type(self) -> str:
        return "StartRunRealtimeReport"

    def execute(self, context: dex.Context, input: RunRealtimeReportInput) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallRunRealtimeReport"), input)


# dex:group group-id:google-analytics-4 group-label:"Google Analytics 4"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[ReportPage]]):
    def get_step_type(self) -> str:
        return "CompleteRunRealtimeReport"

    def execute(self, context: dex.Context, input: QueryResult[ReportPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class RealtimeReportFlow(dex.Flow[RunRealtimeReportInput]):
    """Run one runRealtimeReport read through the static google-analytics-4 connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the realtime report Flow requires the static google-analytics-4 connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_run_realtime_report_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=RunRealtimeReportInput,
            annotations={
                "groupId": "google-analytics-4",
                "groupLabel": "Google Analytics 4",
                "explanation": "Read Google Analytics 4 realtime report rows.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            reported=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleAnalytics4RealtimeReportPython"

    def get_steps(self) -> dex.StepList[RunRealtimeReportInput]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
