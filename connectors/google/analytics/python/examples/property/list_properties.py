# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Analytics 4 properties listing Flow using the listProperties Query."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_analytics import (
    Connection,
    ListPropertiesInput,
    PropertiesPage,
    new_list_properties_step,
)

FLOW_TYPE = "GoogleAnalytics4PropertiesPython"
CONNECTION_NAME = "google-analytics-4"
_CALL_STEP_TYPE = "CallListProperties"
_RESULT = dex.Attribute("google-analytics-4-python-properties", PropertiesPage)


def map_to_operation_input(request: ListPropertiesInput) -> ListPropertiesInput:
    """Send the request unchanged."""
    return request


# dex:group group-id:google-analytics-4 group-label:"Google Analytics 4"
# dex:explanation text:"Start the Google Analytics 4 request."
class _StartRequest(dex.Step[ListPropertiesInput]):
    def get_step_type(self) -> str:
        return "StartListProperties"

    def execute(self, context: dex.Context, input: ListPropertiesInput) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListProperties"), input)


# dex:group group-id:google-analytics-4 group-label:"Google Analytics 4"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[PropertiesPage]]):
    def get_step_type(self) -> str:
        return "CompleteListProperties"

    def execute(self, context: dex.Context, input: QueryResult[PropertiesPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class PropertiesFlow(dex.Flow[ListPropertiesInput]):
    """Run one listProperties read through the static google-analytics-4 connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the properties listing Flow requires the static google-analytics-4 connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_properties_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListPropertiesInput,
            annotations={
                "groupId": "google-analytics-4",
                "groupLabel": "Google Analytics 4",
                "explanation": "Read Google Analytics 4 properties metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleAnalytics4PropertiesPython"

    def get_steps(self) -> dex.StepList[ListPropertiesInput]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
