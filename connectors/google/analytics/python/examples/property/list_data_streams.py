# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Analytics 4 data streams listing Flow using the listDataStreams Query."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_analytics import (
    Connection,
    DataStreamsPage,
    ListDataStreamsInput,
    new_list_data_streams_step,
)

FLOW_TYPE = "GoogleAnalytics4DataStreamsPython"
CONNECTION_NAME = "google-analytics-4"
_CALL_STEP_TYPE = "CallListDataStreams"
_RESULT = dex.Attribute("google-analytics-4-python-data_streams", DataStreamsPage)


def map_to_operation_input(request: ListDataStreamsInput) -> ListDataStreamsInput:
    """Send the request unchanged."""
    return request


# dex:group group-id:google-analytics-4 group-label:"Google Analytics 4"
# dex:explanation text:"Start the Google Analytics 4 request."
class _StartRequest(dex.Step[ListDataStreamsInput]):
    def get_step_type(self) -> str:
        return "StartListDataStreams"

    def execute(self, context: dex.Context, input: ListDataStreamsInput) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListDataStreams"), input)


# dex:group group-id:google-analytics-4 group-label:"Google Analytics 4"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[DataStreamsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListDataStreams"

    def execute(self, context: dex.Context, input: QueryResult[DataStreamsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class DataStreamsFlow(dex.Flow[ListDataStreamsInput]):
    """Run one listDataStreams read through the static google-analytics-4 connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError(
                "the data streams listing Flow requires the static google-analytics-4 connection"
            )
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_data_streams_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListDataStreamsInput,
            annotations={
                "groupId": "google-analytics-4",
                "groupLabel": "Google Analytics 4",
                "explanation": "Read Google Analytics 4 data streams metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleAnalytics4DataStreamsPython"

    def get_steps(self) -> dex.StepList[ListDataStreamsInput]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
